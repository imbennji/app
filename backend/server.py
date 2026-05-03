"""MIDI Melody & Chord Progression Generator API."""
from fastapi import FastAPI, APIRouter, HTTPException
from fastapi.responses import Response
from dotenv import load_dotenv
from starlette.middleware.cors import CORSMiddleware
from motor.motor_asyncio import AsyncIOMotorClient
import os
import logging
import base64
import uuid
from pathlib import Path
from pydantic import BaseModel
from typing import List, Optional
from datetime import datetime, timezone

from data import (
    KEYS, GENRES, MOODS, COMPLEXITIES, CREATIVITY_MODES, SOUND_DEFAULTS,
    NOTE_TO_SEMITONE, SCALE_INTERVALS, INSTRUMENTS, GENRE_INSTRUMENTS,
    DRUM_SOUND_DESIGN,
)
from music_engine import (
    root_to_midi, chord_from_roman, smooth_progression,
    build_chord_layer, build_pad_layer, build_main_melody_rule,
    build_counter_melody_rule, build_texture_layer, build_drum_layer,
    humanize_notes, apply_swing,
    find_key_by_name, pick_key_by_mood, random_key, pick_progression,
)
from midi_builder import build_midi, build_zip_per_layer
from ai_engine import ai_main_melody, ai_counter_melody, ai_sound_design


ROOT_DIR = Path(__file__).parent
load_dotenv(ROOT_DIR / ".env")

mongo_url = os.environ["MONGO_URL"]
client = AsyncIOMotorClient(mongo_url)
db = client[os.environ["DB_NAME"]]

app = FastAPI(title="MIDI Generator API")
api_router = APIRouter(prefix="/api")

logging.basicConfig(level=logging.INFO, format="%(asctime)s - %(name)s - %(levelname)s - %(message)s")
logger = logging.getLogger(__name__)


class GenerateRequest(BaseModel):
    genre: str = "trap"
    key_name: Optional[str] = None
    mood: str = "dark"
    bars: int = 4
    bpm: Optional[int] = None
    complexity: str = "medium"
    humanize: bool = True
    swing: float = 0.0
    creativity_mode: str = "balanced"
    layers_enabled: Optional[List[str]] = None
    key_strategy: str = "specific"
    extended_harmony: bool = False
    drums_enabled: bool = True
    instrument: Optional[str] = None    # one of INSTRUMENTS keys; None = genre default


@api_router.get("/")
async def root():
    return {"message": "MIDI Generator API", "version": "1.0"}


@api_router.get("/options")
async def options():
    return {
        "genres": [{"id": k, **v, "instruments": GENRE_INSTRUMENTS.get(k, [])} for k, v in GENRES.items()],
        "keys": KEYS,
        "moods": MOODS,
        "complexities": COMPLEXITIES,
        "creativity_modes": CREATIVITY_MODES,
        "bar_options": [4, 8],
        "instruments": [{"id": k, **v} for k, v in INSTRUMENTS.items()],
        "genre_instruments": GENRE_INSTRUMENTS,
    }


def _scale_pcs(root_name: str, scale_type: str):
    base = NOTE_TO_SEMITONE[root_name]
    return sorted({(base + i) % 12 for i in SCALE_INTERVALS[scale_type]})


def _validate_request(req: GenerateRequest) -> None:
    if req.genre not in GENRES:
        raise HTTPException(400, f"Unknown genre: {req.genre}")
    if req.mood not in MOODS:
        raise HTTPException(400, f"Unknown mood: {req.mood}")
    if req.bars not in (4, 8):
        raise HTTPException(400, "bars must be 4 or 8")
    if req.complexity not in COMPLEXITIES:
        raise HTTPException(400, "invalid complexity")
    if req.creativity_mode not in CREATIVITY_MODES:
        raise HTTPException(400, "invalid creativity_mode")


def _resolve_instrument(genre: str, requested: Optional[str]):
    """Pick a valid instrument for `genre`, falling back to the genre default
    if the request doesn't match the genre's allowed list."""
    allowed = GENRE_INSTRUMENTS.get(genre, list(INSTRUMENTS.keys()))
    instrument_id = requested if (requested and requested in allowed) else allowed[0]
    return instrument_id, INSTRUMENTS[instrument_id]


def _resolve_key(strategy: str, mood: str, key_name: Optional[str]):
    if strategy == "random":
        return random_key()
    if strategy == "mood":
        return pick_key_by_mood(mood)
    key = find_key_by_name(key_name) if key_name else random_key()
    if key is None:
        raise HTTPException(400, f"Unknown key: {key_name}")
    return key


def _resolve_bpm_and_swing(genre: str, requested_bpm: Optional[int], requested_swing: float):
    g = GENRES[genre]
    if requested_bpm is not None:
        bpm = max(g["bpm_range"][0], min(g["bpm_range"][1], int(requested_bpm)))
    else:
        bpm = g["default_bpm"]
    swing = requested_swing if requested_swing > 0 else g["swing_default"]
    return bpm, swing


def _build_progression(req: GenerateRequest, key: dict, key_root_midi: int):
    """Pick a Roman-numeral progression for the mood, materialise it as voice-led chord
    objects, and return both."""
    roman_prog = pick_progression(key["scale"], req.mood)
    chord_objs = [
        chord_from_roman(r, key_root_midi, key["scale"],
                         extended=req.extended_harmony, key_root_name=key["root"])
        for r in roman_prog
    ]
    chord_objs = smooth_progression(chord_objs)
    return roman_prog, chord_objs


def _build_rule_layers(req: GenerateRequest, chord_objs: list):
    """Build all layers that don't need AI: chords, pad, texture, drums."""
    chord_notes, chord_events = build_chord_layer(chord_objs, req.bars, req.genre)
    pad_notes = build_pad_layer(chord_objs, req.bars)
    texture_notes = build_texture_layer(chord_objs, req.bars)
    drum_notes = (build_drum_layer(req.genre, req.bars, chord_objs, req.complexity)
                  if req.drums_enabled else [])
    return chord_notes, chord_events, pad_notes, texture_notes, drum_notes


async def _build_melodies(req: GenerateRequest, key: dict, chord_objs: list,
                          key_root_midi: int, scale_pcs_list, chord_top: int,
                          progression_names: list):
    """Generate main + counter melody, calling AI per `creativity_mode` and
    falling back to the rule-based engine if AI returns empty."""
    main_notes = None
    counter_notes = None
    if req.creativity_mode in ("balanced", "creative"):
        main_notes = await ai_main_melody(
            req.genre, key["name"], key["scale"], req.mood,
            progression_names, req.bars, req.complexity,
            scale_pcs_list, chord_top,
        )
    if not main_notes:
        main_notes = build_main_melody_rule(
            chord_objs, req.bars, req.genre, req.complexity,
            key_root_midi, key["scale"],
        )
    if req.creativity_mode == "creative":
        counter_notes = await ai_counter_melody(
            req.genre, key["name"], key["scale"], req.mood,
            progression_names, req.bars, scale_pcs_list, chord_top,
        )
    if not counter_notes:
        counter_notes = build_counter_melody_rule(chord_objs, req.bars, key_root_midi, key["scale"])
    return main_notes, counter_notes


async def _build_sound_design(req: GenerateRequest, key: dict, instrument_data: dict):
    """Build sound-design dict (AI or default) and the per-element drum sound dict.
    Overrides chord/main-melody timbres to follow the selected instrument family."""
    sd = None
    if req.creativity_mode == "creative":
        sd = await ai_sound_design(req.genre, key["name"], req.mood, key["scale"])
    if not sd:
        sd = {k: dict(v) for k, v in SOUND_DEFAULTS.items()}

    drum_sd = {k: dict(v) for k, v in DRUM_SOUND_DESIGN.get(req.genre, DRUM_SOUND_DESIGN["pop"]).items()}

    sd["chords"] = {**sd.get("chords", {}), "type": instrument_data["label"].lower()}
    if instrument_data.get("melody_preset", "bell") == "pluck":
        sd["main_melody"] = {
            "type": "guitar pluck lead",
            "tone": "warm, woody, articulate",
            "texture": "plucked, decaying",
            "role": "primary emotional focus, complements the guitar chords",
        }
    else:
        sd["main_melody"] = {
            "type": "soft bell lead",
            "tone": "bright, crystalline",
            "texture": "sharp attack, clean tail",
            "role": "primary emotional focus, sits on top of the piano",
        }
    return sd, drum_sd


def _assemble_layers(enabled: set, chord_notes, main_notes, counter_notes,
                     pad_notes, texture_notes, drum_notes,
                     swing: float, humanize: bool):
    """Filter layers by `enabled`, then apply swing/humanize to melodic layers."""
    layers = {
        "chords": chord_notes if "chords" in enabled else [],
        "main_melody": main_notes if "main_melody" in enabled else [],
        "counter_melody": counter_notes if "counter_melody" in enabled else [],
        "pad": pad_notes if "pad" in enabled else [],
        "texture": texture_notes if "texture" in enabled else [],
        "drums": drum_notes if "drums" in enabled else [],
    }
    if swing > 0:
        for k in ("main_melody", "counter_melody", "texture"):
            layers[k] = apply_swing(layers[k], swing)
    if humanize:
        for k in ("main_melody", "counter_melody", "texture"):
            layers[k] = humanize_notes(layers[k], amount=0.08)
    return layers


@api_router.post("/generate")
async def generate(req: GenerateRequest):
    _validate_request(req)

    instrument_id, instrument_data = _resolve_instrument(req.genre, req.instrument)
    key = _resolve_key(req.key_strategy, req.mood, req.key_name)
    bpm, swing = _resolve_bpm_and_swing(req.genre, req.bpm, req.swing)
    key_root_midi = root_to_midi(key["root"], octave=3)

    roman_prog, chord_objs = _build_progression(req, key, key_root_midi)

    enabled = set(req.layers_enabled or
                  ["chords", "main_melody", "counter_melody", "pad", "texture", "drums"])
    if not req.drums_enabled:
        enabled.discard("drums")

    chord_notes, chord_events, pad_notes, texture_notes, drum_notes = _build_rule_layers(req, chord_objs)

    scale_pcs_list = _scale_pcs(key["root"], key["scale"])
    chord_top = max(c["midi_notes"][-1] for c in chord_objs)
    progression_names = [c["name"] for c in chord_objs]

    main_notes, counter_notes = await _build_melodies(
        req, key, chord_objs, key_root_midi, scale_pcs_list, chord_top, progression_names,
    )
    sd, drum_sd = await _build_sound_design(req, key, instrument_data)

    layers = _assemble_layers(enabled, chord_notes, main_notes, counter_notes,
                              pad_notes, texture_notes, drum_notes, swing, req.humanize)

    pattern = {
        "id": str(uuid.uuid4()),
        "bpm": bpm,
        "genre": req.genre,
        "key": key["name"],
        "scale_type": key["scale"],
        "emotion": key["emotion"],
        "mood": req.mood,
        "bars": req.bars,
        "complexity": req.complexity,
        "humanize": req.humanize,
        "swing": swing,
        "creativity_mode": req.creativity_mode,
        "extended_harmony": req.extended_harmony,
        "drums_enabled": req.drums_enabled,
        "instrument": instrument_id,
        "instrument_data": instrument_data,
        "progression_roman": roman_prog,
        "chords": [
            {"name": c["name"], "degree": c["degree"], "midi_notes": c["midi_notes"], "bar": i}
            for i, c in enumerate(chord_events)
        ],
        "layers": layers,
        "sound_design": sd,
        "drum_sound_design": drum_sd,
        "created_at": datetime.now(timezone.utc).isoformat(),
    }
    pattern["midi_base64"] = build_midi(pattern)

    try:
        await db.patterns.insert_one(dict(pattern))
    except Exception as e:
        logger.warning(f"Mongo insert failed: {e}")

    return pattern


@api_router.get("/history")
async def history(limit: int = 30):
    docs = await db.patterns.find(
        {},
        {"_id": 0, "midi_base64": 0, "layers": 0},
    ).sort("created_at", -1).to_list(limit)
    return docs


@api_router.get("/history/{pattern_id}")
async def history_item(pattern_id: str):
    doc = await db.patterns.find_one({"id": pattern_id}, {"_id": 0})
    if not doc:
        raise HTTPException(404, "Not found")
    return doc


@api_router.post("/remix/{pattern_id}")
async def remix_layer(pattern_id: str, body: dict):
    """Regenerate ONE layer of an existing pattern, preserving everything else.
    Body: {"layer": "main_melody" | "counter_melody" | "chords" | "drums"}
    Creates a NEW pattern (new id) so the original stays in history.
    """
    layer = body.get("layer", "main_melody")
    if layer not in {"main_melody", "counter_melody", "chords", "drums"}:
        raise HTTPException(400, f"Cannot remix layer: {layer}")

    src = await db.patterns.find_one({"id": pattern_id}, {"_id": 0})
    if not src:
        raise HTTPException(404, "Source pattern not found")

    key = find_key_by_name(src["key"])
    if not key:
        raise HTTPException(400, f"Invalid key in source: {src['key']}")
    if src["genre"] not in GENRES:
        raise HTTPException(400, f"Unknown genre in source: {src['genre']}")

    return await _do_remix(src, key, pattern_id, layer)


async def _do_remix(src, key, pattern_id, layer):
    key_root_midi = root_to_midi(key["root"], octave=3)
    chord_objs = [
        chord_from_roman(r, key_root_midi, key["scale"],
                         extended=src.get("extended_harmony", False),
                         key_root_name=key["root"])
        for r in src["progression_roman"]
    ]
    chord_objs = smooth_progression(chord_objs)

    new_layers = dict(src["layers"])
    scale_pcs_list = _scale_pcs(key["root"], key["scale"])
    chord_top = max(c["midi_notes"][-1] for c in chord_objs)
    progression_names = [c["name"] for c in chord_objs]

    if layer == "main_melody":
        new_layers["main_melody"] = await _remix_main_melody(
            src, key, chord_objs, key_root_midi, scale_pcs_list, chord_top, progression_names
        )
    elif layer == "counter_melody":
        new_layers["counter_melody"] = await _remix_counter_melody(
            src, key, chord_objs, key_root_midi, scale_pcs_list, chord_top, progression_names
        )
    elif layer == "chords":
        chord_objs = _remix_chords(src, key, key_root_midi, new_layers)
    elif layer == "drums":
        new_layers["drums"] = build_drum_layer(src["genre"], src["bars"], chord_objs, src.get("complexity", "medium"))

    new_pattern = {
        **src,
        "id": str(uuid.uuid4()),
        "layers": new_layers,
        "remixed_from": pattern_id,
        "remixed_layer": layer,
        "created_at": datetime.now(timezone.utc).isoformat(),
    }
    new_pattern["midi_base64"] = build_midi(new_pattern)

    try:
        await db.patterns.insert_one(dict(new_pattern))
    except Exception as e:
        logger.warning(f"Mongo insert failed: {e}")

    return new_pattern


async def _remix_main_melody(src, key, chord_objs, key_root_midi, scale_pcs_list, chord_top, progression_names):
    new_notes = None
    if src.get("creativity_mode") in ("balanced", "creative"):
        new_notes = await ai_main_melody(
            src["genre"], key["name"], key["scale"], src["mood"],
            progression_names, src["bars"], src["complexity"],
            scale_pcs_list, chord_top,
        )
    if not new_notes:
        new_notes = build_main_melody_rule(
            chord_objs, src["bars"], src["genre"], src["complexity"],
            key_root_midi, key["scale"],
        )
    if src.get("humanize"):
        new_notes = humanize_notes(new_notes, amount=0.08)
    if (src.get("swing") or 0) > 0:
        new_notes = apply_swing(new_notes, src["swing"])
    return new_notes


async def _remix_counter_melody(src, key, chord_objs, key_root_midi, scale_pcs_list, chord_top, progression_names):
    new_notes = None
    if src.get("creativity_mode") == "creative":
        new_notes = await ai_counter_melody(
            src["genre"], key["name"], key["scale"], src["mood"],
            progression_names, src["bars"], scale_pcs_list, chord_top,
        )
    if not new_notes:
        new_notes = build_counter_melody_rule(chord_objs, src["bars"], key_root_midi, key["scale"])
    if src.get("humanize"):
        new_notes = humanize_notes(new_notes, amount=0.08)
    return new_notes


def _remix_chords(src, key, key_root_midi, new_layers):
    """Pick a new progression and rebuild all chord-dependent layers."""
    new_roman = pick_progression(key["scale"], src["mood"])
    new_chord_objs = [
        chord_from_roman(r, key_root_midi, key["scale"],
                         extended=src.get("extended_harmony", False),
                         key_root_name=key["root"])
        for r in new_roman
    ]
    new_chord_objs = smooth_progression(new_chord_objs)
    cn, ce = build_chord_layer(new_chord_objs, src["bars"], src["genre"])
    new_layers["chords"] = cn
    new_layers["pad"] = build_pad_layer(new_chord_objs, src["bars"])
    new_layers["texture"] = build_texture_layer(new_chord_objs, src["bars"])
    if src.get("drums_enabled"):
        new_layers["drums"] = build_drum_layer(src["genre"], src["bars"], new_chord_objs, src.get("complexity", "medium"))
    src["progression_roman"] = new_roman
    src["chords"] = [
        {"name": c["name"], "degree": c["degree"], "midi_notes": c["midi_notes"], "bar": i}
        for i, c in enumerate(ce)
    ]
    return new_chord_objs


@api_router.get("/midi/{pattern_id}")
async def download_midi(pattern_id: str):
    doc = await db.patterns.find_one(
        {"id": pattern_id},
        {"_id": 0, "midi_base64": 1, "key": 1, "genre": 1},
    )
    if not doc:
        raise HTTPException(404, "Not found")
    midi_bytes = base64.b64decode(doc["midi_base64"])
    safe_name = f"{doc['genre']}_{doc['key'].replace(' ', '_')}_{pattern_id[:8]}.mid"
    return Response(
        content=midi_bytes,
        media_type="audio/midi",
        headers={"Content-Disposition": f'attachment; filename="{safe_name}"'},
    )


@api_router.get("/midi-zip/{pattern_id}")
async def download_zip(pattern_id: str):
    """Per-layer .mid files inside a zip (Ableton/Logic-friendly workflow)."""
    doc = await db.patterns.find_one({"id": pattern_id}, {"_id": 0})
    if not doc:
        raise HTTPException(404, "Not found")
    zip_bytes = build_zip_per_layer(doc)
    safe_name = f"{doc['genre']}_{doc['key'].replace(' ', '_')}_{pattern_id[:8]}_per-layer.zip"
    return Response(
        content=zip_bytes,
        media_type="application/zip",
        headers={"Content-Disposition": f'attachment; filename="{safe_name}"'},
    )


@api_router.delete("/history/{pattern_id}")
async def delete_pattern(pattern_id: str):
    res = await db.patterns.delete_one({"id": pattern_id})
    if res.deleted_count == 0:
        raise HTTPException(404, "Not found")
    return {"deleted": True}


app.include_router(api_router)

app.add_middleware(
    CORSMiddleware,
    allow_credentials=True,
    allow_origins=os.environ.get("CORS_ORIGINS", "*").split(","),
    allow_methods=["*"],
    allow_headers=["*"],
)


@app.on_event("shutdown")
async def shutdown_db_client():
    client.close()
