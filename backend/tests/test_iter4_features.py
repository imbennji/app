"""Iteration 4 backend tests: rap->hiphop rename, instrument selector with genre filtering,
GM program overrides in MIDI export for chords / lead-style melody."""
import os
import base64
import io
import pytest
import requests
from mido import MidiFile

BASE_URL = os.environ["REACT_APP_BACKEND_URL"].rstrip("/")


@pytest.fixture(scope="module")
def client():
    s = requests.Session()
    s.headers.update({"Content-Type": "application/json"})
    return s


def _gen(client, **overrides):
    payload = {
        "genre": "hiphop", "mood": "dark", "bars": 4, "complexity": "medium",
        "humanize": False, "swing": 0, "creativity_mode": "strict",
        "key_strategy": "specific", "key_name": "F# minor",
        "drums_enabled": True,
    }
    payload.update(overrides)
    r = client.post(f"{BASE_URL}/api/generate", json=payload, timeout=25)
    assert r.status_code == 200, r.text
    return r.json()


def _program_changes(midi_b64, track_name):
    """Return program values for program_change messages on track matching name."""
    raw = base64.b64decode(midi_b64)
    mid = MidiFile(file=io.BytesIO(raw))
    progs = []
    for trk in mid.tracks:
        name = None
        for msg in trk:
            if msg.type == "track_name":
                name = msg.name
                break
        if name == track_name:
            for msg in trk:
                if msg.type == "program_change":
                    progs.append(msg.program)
    return progs


# --- Options endpoint: hiphop replaces rap, instruments list, per-genre instruments ---
class TestOptionsIter4:
    def test_options_has_hiphop_not_rap(self, client):
        r = client.get(f"{BASE_URL}/api/options", timeout=10)
        assert r.status_code == 200
        data = r.json()
        ids = [g["id"] for g in data["genres"]]
        assert "hiphop" in ids
        assert "rap" not in ids

    def test_hiphop_bpm_range_and_default(self, client):
        data = client.get(f"{BASE_URL}/api/options", timeout=10).json()
        h = next(g for g in data["genres"] if g["id"] == "hiphop")
        assert h["bpm_range"] == [70, 100]
        assert h["default_bpm"] == 88

    def test_options_instruments_list(self, client):
        data = client.get(f"{BASE_URL}/api/options", timeout=10).json()
        assert "instruments" in data
        ids = [i["id"] for i in data["instruments"]]
        expected = ["piano", "electric_piano", "rhodes", "guitar_acoustic",
                    "guitar_clean", "synth_pluck", "synth_lead", "synth_keys", "bell"]
        assert len(data["instruments"]) == 9
        assert set(ids) == set(expected)
        for i in data["instruments"]:
            assert "label" in i and "gm" in i and "tone_preset" in i

    def test_genre_instruments_per_genre(self, client):
        data = client.get(f"{BASE_URL}/api/options", timeout=10).json()
        expected = {
            "hiphop": ["rhodes", "piano", "electric_piano", "guitar_acoustic", "synth_keys", "bell"],
            "trap":   ["bell", "synth_pluck", "rhodes", "synth_keys", "piano"],
            "pop":    ["piano", "electric_piano", "guitar_clean", "synth_pluck", "synth_lead"],
            "house":  ["rhodes", "synth_pluck", "synth_lead", "piano", "electric_piano"],
            "techno": ["synth_pluck", "synth_lead", "synth_keys", "bell", "rhodes"],
        }
        for g in data["genres"]:
            assert g["instruments"] == expected[g["id"]], f"{g['id']}: {g['instruments']}"


# --- /api/generate: genre rename validation & defaults ---
class TestGenerateIter4:
    def test_hiphop_generates_ok(self, client):
        p = _gen(client, genre="hiphop")
        assert p["genre"] == "hiphop"
        assert 70 <= p["bpm"] <= 100

    def test_rap_rejected_400(self, client):
        r = client.post(f"{BASE_URL}/api/generate",
                        json={"genre": "rap", "mood": "dark"}, timeout=15)
        assert r.status_code == 400
        assert "rap" in r.text.lower()

    def test_hiphop_default_instrument_is_rhodes(self, client):
        p = _gen(client, genre="hiphop", instrument=None)
        assert p["instrument"] == "rhodes"
        assert p["instrument_data"]["gm"] == 4
        assert p["instrument_data"]["tone_preset"] == "rhodes"

    def test_trap_default_instrument_is_bell(self, client):
        p = _gen(client, genre="trap", instrument=None, key_name="G minor")
        assert p["instrument"] == "bell"

    def test_pop_default_instrument_is_piano(self, client):
        p = _gen(client, genre="pop", instrument=None, key_name="C major", mood="happy")
        assert p["instrument"] == "piano"

    def test_hiphop_with_bell_instrument(self, client):
        p = _gen(client, genre="hiphop", instrument="bell")
        assert p["instrument"] == "bell"
        assert p["instrument_data"]["gm"] == 14
        assert p["instrument_data"]["tone_preset"] == "bell"
        # sound_design.chords.type overridden to instrument label (lowercased)
        assert p["sound_design"]["chords"]["type"] == "bell"

    def test_hiphop_with_disallowed_instrument_falls_back(self, client):
        """guitar_clean is NOT in hiphop list -> falls back to hiphop default (rhodes)."""
        p = _gen(client, genre="hiphop", instrument="guitar_clean")
        assert p["instrument"] == "rhodes"
        assert p["sound_design"]["chords"]["type"] == "rhodes"

    def test_piano_chord_type_is_label_lowercased(self, client):
        p = _gen(client, genre="pop", instrument="piano", key_name="C major", mood="happy")
        assert p["instrument"] == "piano"
        # label is "Acoustic Piano"
        assert p["sound_design"]["chords"]["type"] == "acoustic piano"

    def test_hiphop_drums_have_snare_not_clap(self, client):
        p = _gen(client, genre="hiphop", drums_enabled=True)
        roles = {n.get("drum_role") for n in p["layers"]["drums"]}
        for r in ("kick", "snare", "hat", "open_hat", "perc", "808"):
            assert r in roles, f"missing {r} in {roles}"
        assert "clap" not in roles, "hiphop should use snare not clap"


# --- MIDI program_change verification per instrument ---
class TestMidiProgramsIter4:
    def test_chords_program_piano_is_0(self, client):
        p = _gen(client, genre="pop", instrument="piano", key_name="C major", mood="happy")
        progs = _program_changes(p["midi_base64"], "chords")
        assert progs == [0], progs

    def test_chords_program_rhodes_is_4(self, client):
        p = _gen(client, genre="hiphop", instrument="rhodes")
        progs = _program_changes(p["midi_base64"], "chords")
        assert progs == [4], progs

    def test_chords_program_bell_is_14(self, client):
        p = _gen(client, genre="hiphop", instrument="bell")
        progs = _program_changes(p["midi_base64"], "chords")
        assert progs == [14], progs

    def test_chords_program_guitar_clean_is_27(self, client):
        # guitar_clean is only allowed on pop
        p = _gen(client, genre="pop", instrument="guitar_clean", key_name="C major", mood="happy")
        progs = _program_changes(p["midi_base64"], "chords")
        assert progs == [27], progs

    def test_chords_program_synth_lead_is_81(self, client):
        p = _gen(client, genre="house", instrument="synth_lead", key_name="C major", mood="happy")
        progs = _program_changes(p["midi_base64"], "chords")
        assert progs == [81], progs

    def test_main_melody_program_lead_overrides_to_81(self, client):
        """synth_lead is a 'lead-style' preset -> main_melody should also use gm=81."""
        p = _gen(client, genre="house", instrument="synth_lead", key_name="C major", mood="happy")
        progs = _program_changes(p["midi_base64"], "main_melody")
        assert progs == [81], progs

    def test_main_melody_program_piano_keeps_default_80(self, client):
        """piano is NOT a lead-style preset -> main_melody default program 80 retained."""
        p = _gen(client, genre="pop", instrument="piano", key_name="C major", mood="happy")
        progs = _program_changes(p["midi_base64"], "main_melody")
        assert progs == [80], progs


# --- Regression: remix & zip still work on hiphop ---
class TestRegressionIter4:
    def test_remix_main_on_hiphop(self, client):
        p = _gen(client, genre="hiphop", instrument="rhodes")
        r = client.post(f"{BASE_URL}/api/remix/{p['id']}",
                        json={"layer": "main_melody"}, timeout=25)
        assert r.status_code == 200, r.text
        q = r.json()
        assert q["id"] != p["id"]
        assert q["genre"] == "hiphop"
        assert q["instrument"] == "rhodes"

    def test_midi_zip_contains_bass_808(self, client):
        import zipfile
        p = _gen(client, genre="hiphop", drums_enabled=True)
        r = client.get(f"{BASE_URL}/api/midi-zip/{p['id']}", timeout=20)
        assert r.status_code == 200
        zf = zipfile.ZipFile(io.BytesIO(r.content))
        names = zf.namelist()
        assert any("bass_808.mid" in n for n in names), f"no bass_808 in {names}"
