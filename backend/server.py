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
    NOTE_TO_SEMITONE, SCALE_INTERVALS,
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
    extended_harmony: bool = False     # 7th chords instead of triads
    drums_enabled: bool = True          # add drum layer matching genre groove


@api_router.get("/")
async def root():
    return {"message": "MIDI Generator API", "version": "1.0"}


@api_router.get("/options")
async def options():
    return {
        "genres": [{"id": k, **v} for k, v in GENRES.items()],
        "keys": KEYS,
        "moods": MOODS,
        "complexities": COMPLEXITIES,
        "creativity_modes": CREATIVITY_MODES,
        "bar_options": [4, 8],
    }


def _scale_pcs(root_name: str, scale_type: str):
    base = NOTE_TO_SEMITONE[root_name]
    return sorted({(base + i) % 12 for i in SCALE_INTERVALS[scale_type]})


@api_router.post("/generate")
async def generate(req: GenerateRequest):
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

    if req.key_strategy == "random":
        key = random_key()
    elif req.key_strategy == "mood":
        key = pick_key_by_mood(req.mood)
    else:
        key = find_key_by_name(req.key_name) if req.key_name else random_key()
        if key is None:
            raise HTTPException(400, f"Unknown key: {req.key_name}")

    g = GENRES[req.genre]
    if req.bpm is not None:
        bpm = max(g["bpm_range"][0], min(g["bpm_range"][1], int(req.bpm)))
    else:
        bpm = g["default_bpm"]
    swing = req.swing if req.swing > 0 else g["swing_default"]

    roman_prog = pick_progression(key["scale"], req.mood)
    key_root_midi = root_to_midi(key["root"], octave=3)
    chord_objs = [
        chord_from_roman(r, key_root_midi, key["scale"], extended=req.extended_harmony)
        for r in roman_prog
    ]
    chord_objs = smooth_progression(chord_objs)

    enabled = set(req.layers_enabled or ["chords", "main_melody", "counter_melody", "pad", "texture", "drums"])
    if not req.drums_enabled:
        enabled.discard("drums")

    chord_notes, chord_events = build_chord_layer(chord_objs, req.bars, req.genre)
    pad_notes = build_pad_layer(chord_objs, req.bars)
    texture_notes = build_texture_layer(chord_objs, req.bars)
    drum_notes = build_drum_layer(req.genre, req.bars) if req.drums_enabled else []

    scale_pcs_list = _scale_pcs(key["root"], key["scale"])
    chord_top = max(c["midi_notes"][-1] for c in chord_objs)
    progression_names = [c["name"] for c in chord_objs]

    main_notes = None
    counter_notes = None
    use_ai_main = req.creativity_mode in ("balanced", "creative")
    use_ai_counter = req.creativity_mode == "creative"

    if use_ai_main:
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

    if use_ai_counter:
        counter_notes = await ai_counter_melody(
            req.genre, key["name"], key["scale"], req.mood,
            progression_names, req.bars, scale_pcs_list, chord_top,
        )
    if not counter_notes:
        counter_notes = build_counter_melody_rule(chord_objs, req.bars, key_root_midi, key["scale"])

    sd = None
    if req.creativity_mode == "creative":
        sd = await ai_sound_design(req.genre, key["name"], req.mood, key["scale"])
    if not sd:
        sd = {k: dict(v) for k, v in SOUND_DEFAULTS.items()}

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
    if req.humanize:
        for k in ("main_melody", "counter_melody", "texture"):
            layers[k] = humanize_notes(layers[k], amount=0.08)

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
        "progression_roman": roman_prog,
        "chords": [
            {"name": c["name"], "degree": c["degree"], "midi_notes": c["midi_notes"], "bar": i}
            for i, c in enumerate(chord_events)
        ],
        "layers": layers,
        "sound_design": sd,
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
