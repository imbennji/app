"""Build standard MIDI files using mido."""
from io import BytesIO
import base64
import zipfile
from mido import Message, MidiFile, MidiTrack, MetaMessage, bpm2tempo

TICKS_PER_BEAT = 480
TICKS_PER_16TH = TICKS_PER_BEAT // 4  # 120

LAYER_PROGRAMS = {
    "chords": 4,           # Electric Piano 1 (default - overridden by pattern.instrument)
    "main_melody": 80,     # Lead 1 (square)
    "counter_melody": 11,  # Vibraphone
    "pad": 89,             # Pad 2 (warm)
    "texture": 98,         # FX 3 (crystal)
    "drums": 0,            # ignored on channel 9
}


def _program_for_layer(pattern, layer_name: str) -> int:
    """Resolve GM program for a layer. The selected `instrument` overrides the
    chords + main_melody defaults so the exported MIDI matches the user's choice."""
    inst = (pattern or {}).get("instrument_data") or {}
    inst_gm = inst.get("gm")
    if inst_gm is not None:
        if layer_name == "chords":
            return inst_gm
        if layer_name == "main_melody":
            # If instrument is a "lead" type, use it on melody too; otherwise default
            return inst_gm if inst.get("tone_preset") in {"synth_lead", "synth_pluck", "bell", "guitar_clean", "guitar_acoustic"} else LAYER_PROGRAMS["main_melody"]
    return LAYER_PROGRAMS.get(layer_name, 0)

LAYER_CHANNELS = {
    "chords": 0,
    "main_melody": 1,
    "counter_melody": 2,
    "pad": 3,
    "texture": 4,
    "drums": 9,            # GM percussion channel
}


def _events_from_notes(notes):
    """notes: list of {midi, start, duration, velocity}. Returns sorted events."""
    events = []
    for n in notes:
        start_tick = int(n["start"] * TICKS_PER_16TH)
        end_tick = start_tick + max(1, int(n["duration"] * TICKS_PER_16TH))
        events.append((start_tick, "on", n["midi"], n.get("velocity", 90)))
        events.append((end_tick, "off", n["midi"], 0))
    events.sort(key=lambda x: (x[0], 0 if x[1] == "off" else 1))
    return events


def _add_meta(track, bpm: int, name: str):
    track.append(MetaMessage("set_tempo", tempo=bpm2tempo(bpm), time=0))
    track.append(MetaMessage("time_signature", numerator=4, denominator=4, time=0))
    track.append(MetaMessage("track_name", name=name, time=0))


def _layer_to_track(layer_name: str, notes, include_program: bool = True, pattern=None):
    """Render a layer's notes into a fresh MidiTrack."""
    track = MidiTrack()
    ch = LAYER_CHANNELS.get(layer_name, 0)
    track.append(MetaMessage("track_name", name=layer_name, time=0))
    if include_program and ch != 9:
        program = _program_for_layer(pattern, layer_name)
        track.append(Message("program_change", channel=ch, program=program, time=0))

    events = _events_from_notes(notes)
    last_tick = 0
    for tick, etype, note, vel in events:
        delta = tick - last_tick
        if etype == "on":
            track.append(Message("note_on", channel=ch, note=note, velocity=vel, time=delta))
        else:
            track.append(Message("note_off", channel=ch, note=note, velocity=0, time=delta))
        last_tick = tick
    return track


def build_midi(pattern):
    """Combined multi-track MIDI (drag once, all instruments). Returns base64 bytes."""
    mid = MidiFile(ticks_per_beat=TICKS_PER_BEAT)

    tempo_track = MidiTrack()
    mid.tracks.append(tempo_track)
    _add_meta(tempo_track, pattern["bpm"], f"{pattern['key']} {pattern['genre']}")

    for layer_name, notes in pattern["layers"].items():
        if not notes:
            continue
        if layer_name == "drums":
            # Split out 808 onto its own pitched track (channel 5, Synth Bass)
            drum_notes = [n for n in notes if n.get("drum_role") != "808"]
            sub_notes = [n for n in notes if n.get("drum_role") == "808"]
            if drum_notes:
                mid.tracks.append(_layer_to_track("drums", drum_notes, pattern=pattern))
            if sub_notes:
                bass_track = MidiTrack()
                bass_track.append(MetaMessage("track_name", name="bass_808", time=0))
                bass_track.append(Message("program_change", channel=5, program=38, time=0))
                events = _events_from_notes(sub_notes)
                last_tick = 0
                for tick, etype, note, vel in events:
                    delta = tick - last_tick
                    if etype == "on":
                        bass_track.append(Message("note_on", channel=5, note=note, velocity=vel, time=delta))
                    else:
                        bass_track.append(Message("note_off", channel=5, note=note, velocity=0, time=delta))
                    last_tick = tick
                mid.tracks.append(bass_track)
        else:
            mid.tracks.append(_layer_to_track(layer_name, notes, pattern=pattern))

    buf = BytesIO()
    mid.save(file=buf)
    return base64.b64encode(buf.getvalue()).decode("ascii")


def build_layer_midi(pattern, layer_name: str):
    """Single-layer MIDI bytes (for per-layer/Ableton workflow)."""
    notes = pattern["layers"].get(layer_name, [])
    mid = MidiFile(ticks_per_beat=TICKS_PER_BEAT)
    tempo_track = MidiTrack()
    mid.tracks.append(tempo_track)
    _add_meta(tempo_track, pattern["bpm"], f"{layer_name} - {pattern['key']}")
    if notes:
        track = MidiTrack()
        ch = 9 if layer_name == "drums" else 0
        track.append(MetaMessage("track_name", name=layer_name, time=0))
        if ch != 9:
            program = _program_for_layer(pattern, layer_name)
            track.append(Message("program_change", channel=ch, program=program, time=0))

        events = _events_from_notes(notes)
        last_tick = 0
        for tick, etype, note, vel in events:
            delta = tick - last_tick
            if etype == "on":
                track.append(Message("note_on", channel=ch, note=note, velocity=vel, time=delta))
            else:
                track.append(Message("note_off", channel=ch, note=note, velocity=0, time=delta))
            last_tick = tick
        mid.tracks.append(track)
    buf = BytesIO()
    mid.save(file=buf)
    return buf.getvalue()


def build_zip_per_layer(pattern):
    """Zip with one .mid per non-empty layer. Returns raw bytes (not base64)."""
    buf = BytesIO()
    safe_key = pattern["key"].replace(" ", "_")
    base = f"{pattern['genre']}_{safe_key}_{pattern['id'][:8]}"
    with zipfile.ZipFile(buf, "w", zipfile.ZIP_DEFLATED) as zf:
        for layer_name, notes in pattern["layers"].items():
            if not notes:
                continue
            if layer_name == "drums":
                drum_notes = [n for n in notes if n.get("drum_role") != "808"]
                sub_notes = [n for n in notes if n.get("drum_role") == "808"]
                if drum_notes:
                    pat_drums = {**pattern, "layers": {**pattern["layers"], "drums": drum_notes}}
                    zf.writestr(f"{base}/drums.mid", build_layer_midi(pat_drums, "drums"))
                if sub_notes:
                    # Render 808 as a pitched bass layer on channel 0 with synth-bass program
                    pat_808 = {**pattern, "layers": {**pattern["layers"], "bass_808": sub_notes}}
                    # use a dedicated builder path for 808 since it's pitched
                    zf.writestr(f"{base}/bass_808.mid", _build_pitched_bass_midi(pat_808, sub_notes))
            else:
                zf.writestr(f"{base}/{layer_name}.mid", build_layer_midi(pattern, layer_name))
        # Always include the combined file too
        combined = base64.b64decode(pattern["midi_base64"])
        zf.writestr(f"{base}/{base}_combined.mid", combined)
    return buf.getvalue()


def _build_pitched_bass_midi(pattern, sub_notes):
    """Single-layer .mid for 808 sub-bass on channel 0 with Synth Bass program."""
    mid = MidiFile(ticks_per_beat=TICKS_PER_BEAT)
    tempo_track = MidiTrack()
    mid.tracks.append(tempo_track)
    _add_meta(tempo_track, pattern["bpm"], f"bass_808 - {pattern['key']}")
    track = MidiTrack()
    track.append(MetaMessage("track_name", name="bass_808", time=0))
    track.append(Message("program_change", channel=0, program=38, time=0))
    events = _events_from_notes(sub_notes)
    last_tick = 0
    for tick, etype, note, vel in events:
        delta = tick - last_tick
        if etype == "on":
            track.append(Message("note_on", channel=0, note=note, velocity=vel, time=delta))
        else:
            track.append(Message("note_off", channel=0, note=note, velocity=0, time=delta))
        last_tick = tick
    mid.tracks.append(track)
    buf = BytesIO()
    mid.save(file=buf)
    return buf.getvalue()
