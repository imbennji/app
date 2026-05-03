"""Build standard MIDI files using mido."""
from io import BytesIO
import base64
import mido
from mido import Message, MidiFile, MidiTrack, MetaMessage, bpm2tempo

TICKS_PER_BEAT = 480
TICKS_PER_16TH = TICKS_PER_BEAT // 4  # 120

LAYER_PROGRAMS = {
    "chords": 4,         # Electric Piano 1
    "main_melody": 80,   # Lead 1 (square)
    "counter_melody": 11, # Vibraphone
    "pad": 89,           # Pad 2 (warm)
    "texture": 98,       # FX 3 (crystal)
}

LAYER_CHANNELS = {
    "chords": 0,
    "main_melody": 1,
    "counter_melody": 2,
    "pad": 3,
    "texture": 4,
}


def _events_from_notes(notes):
    """notes: list of {midi, start, duration, velocity} (positions in 16ths)
    Returns sorted list of (tick, type, channel, note, velocity).
    """
    events = []
    for n in notes:
        start_tick = int(n["start"] * TICKS_PER_16TH)
        end_tick = start_tick + max(1, int(n["duration"] * TICKS_PER_16TH))
        events.append((start_tick, "on", n["midi"], n.get("velocity", 90)))
        events.append((end_tick, "off", n["midi"], 0))
    events.sort(key=lambda x: (x[0], 0 if x[1] == "off" else 1))
    return events


def build_midi(pattern):
    """Build a multi-track MIDI file from a pattern dict.
    Returns base64-encoded MIDI bytes.
    """
    mid = MidiFile(ticks_per_beat=TICKS_PER_BEAT)

    # Tempo track
    tempo_track = MidiTrack()
    mid.tracks.append(tempo_track)
    tempo_track.append(MetaMessage("set_tempo", tempo=bpm2tempo(pattern["bpm"]), time=0))
    tempo_track.append(MetaMessage("time_signature", numerator=4, denominator=4, time=0))
    tempo_track.append(MetaMessage("track_name", name=f"{pattern['key']} {pattern['genre']}", time=0))

    # Per-layer tracks
    for layer_name, notes in pattern["layers"].items():
        if not notes:
            continue
        track = MidiTrack()
        mid.tracks.append(track)
        ch = LAYER_CHANNELS.get(layer_name, 0)
        program = LAYER_PROGRAMS.get(layer_name, 0)
        track.append(MetaMessage("track_name", name=layer_name, time=0))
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

    buf = BytesIO()
    mid.save(file=buf)
    return base64.b64encode(buf.getvalue()).decode("ascii")
