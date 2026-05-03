"""Iteration 2 backend tests: 7th chords (extended_harmony), drums, DAW exports (.mid + .zip)."""
import os
import io
import re
import base64
import zipfile
import pytest
import requests
import mido

BASE_URL = os.environ["REACT_APP_BACKEND_URL"].rstrip("/")

CREATED_IDS: list[str] = []
SEVENTH_RE = re.compile(r"(maj7|m7b5|m7|7)$")


@pytest.fixture(scope="module")
def client():
    s = requests.Session()
    s.headers.update({"Content-Type": "application/json"})
    return s


def _generate(client, **overrides):
    payload = {
        "genre": "trap",
        "mood": "dark",
        "bars": 4,
        "complexity": "medium",
        "creativity_mode": "strict",
        "key_strategy": "specific",
        "key_name": "F# minor",
        "humanize": False,
        "extended_harmony": False,
        "drums_enabled": True,
    }
    payload.update(overrides)
    r = client.post(f"{BASE_URL}/api/generate", json=payload, timeout=60)
    assert r.status_code == 200, r.text
    p = r.json()
    CREATED_IDS.append(p["id"])
    return p


# ---------------- Extended Harmony (7th chords) ----------------
class TestExtendedHarmony:
    def test_triads_when_disabled(self, client):
        p = _generate(client, extended_harmony=False)
        assert p["extended_harmony"] is False
        # Chords should have 3 notes (triads)
        for c in p["chords"]:
            assert len(c["midi_notes"]) == 3, f"expected triad, got {c}"
        # Names must NOT end in 7/maj7/m7/m7b5
        for c in p["chords"]:
            assert not SEVENTH_RE.search(c["name"]), f"unexpected 7th: {c['name']}"

    def test_seventh_chords_when_enabled(self, client):
        p = _generate(client, extended_harmony=True, key_name="F# minor")
        assert p["extended_harmony"] is True
        # All chord names should be 7th variants
        for c in p["chords"]:
            assert SEVENTH_RE.search(c["name"]), f"not a 7th chord: {c['name']}"
            assert len(c["midi_notes"]) == 4, f"expected 4-note 7th: {c}"

    def test_seventh_chord_naming_major_key(self, client):
        p = _generate(client, extended_harmony=True, key_name="C major", mood="happy")
        # In C major, I=Cmaj7, V=G7, ii=Dm7, iii=Em7, IV=Fmaj7, vi=Am7
        valid_names = {"Cmaj7", "Dm7", "Em7", "Fmaj7", "G7", "Am7", "Bm7b5"}
        for c in p["chords"]:
            assert c["name"] in valid_names, f"unexpected 7th name in C major: {c['name']}"


# ---------------- Drums ----------------
class TestDrums:
    def test_drums_enabled_populates_layer(self, client):
        p = _generate(client, genre="house", drums_enabled=True, mood="happy", key_name="C major")
        assert p["drums_enabled"] is True
        drums = p["layers"]["drums"]
        assert len(drums) > 0, "drums layer empty"
        # All drum notes should be in the GM percussion range used
        drum_pitches = {n["midi"] for n in drums}
        assert drum_pitches.issubset({36, 38, 39, 42, 46, 49, 56, 37}), f"unexpected drum pitches: {drum_pitches}"
        # House should have kick on every beat (36 at 0,4,8,12 of bar)
        kicks = sorted(n["start"] for n in drums if n["midi"] == 36 and n["start"] < 16)
        assert 0 in kicks and 4 in kicks and 8 in kicks and 12 in kicks, f"house kick missing four-on-floor: {kicks}"
        # House uses clap (39) not snare
        assert 39 in drum_pitches

    def test_drums_disabled_is_empty(self, client):
        p = _generate(client, drums_enabled=False)
        assert p["drums_enabled"] is False
        assert p["layers"]["drums"] == []

    def test_drums_included_in_sound_design(self, client):
        p = _generate(client, drums_enabled=True)
        assert "drums" in p["sound_design"]
        sd = p["sound_design"]["drums"]
        for k in ("type", "tone", "texture", "role"):
            assert sd.get(k) and isinstance(sd[k], str)


# ---------------- Per-chord rhythm variation ----------------
class TestChordRhythmVariation:
    def test_house_bar4_differs_from_bar1(self, client):
        p = _generate(client, genre="house", mood="happy", key_name="C major", bars=4)
        chord_notes = p["layers"]["chords"]
        # Get unique (start_within_bar, duration) events per bar
        def bar_rhythm(bar):
            pairs = sorted({(round(n["start"] - bar * 16, 3), round(n["duration"], 3))
                            for n in chord_notes
                            if bar * 16 <= n["start"] < (bar + 1) * 16})
            return pairs
        bar1 = bar_rhythm(0)
        bar4 = bar_rhythm(3)
        # House chord_variations: bar 4 has (10,4) instead of (10,2) -> should differ
        assert bar1 != bar4, f"bar1 rhythm same as bar4 (expected variation): {bar1}"


# ---------------- Response fields ----------------
class TestResponseFields:
    def test_new_fields_present(self, client):
        p = _generate(client)
        assert "extended_harmony" in p
        assert "drums_enabled" in p
        assert "drums" in p["layers"]


# ---------------- /api/midi combined (drums on channel 9) ----------------
class TestCombinedMidi:
    def test_combined_midi_has_drums_channel_9(self, client):
        p = _generate(client, genre="house", drums_enabled=True, mood="happy", key_name="C major")
        r = client.get(f"{BASE_URL}/api/midi/{p['id']}", timeout=20)
        assert r.status_code == 200
        mf = mido.MidiFile(file=io.BytesIO(r.content))
        # Find at least one note_on on channel 9
        ch9_notes = [m for t in mf.tracks for m in t
                     if m.type == "note_on" and getattr(m, "channel", None) == 9]
        assert len(ch9_notes) > 0, "no drum notes on channel 9"


# ---------------- /api/midi-zip (per-layer zip) ----------------
class TestMidiZip:
    def test_zip_contains_per_layer_and_combined(self, client):
        p = _generate(client, genre="house", drums_enabled=True, mood="happy",
                      key_name="C major", creativity_mode="strict")
        r = client.get(f"{BASE_URL}/api/midi-zip/{p['id']}", timeout=30)
        assert r.status_code == 200
        assert r.headers.get("content-type", "").startswith("application/zip")
        assert "attachment" in r.headers.get("content-disposition", "").lower()
        zf = zipfile.ZipFile(io.BytesIO(r.content))
        names = zf.namelist()
        # Should have at least 6 per-layer + 1 combined
        assert any(n.endswith("/chords.mid") for n in names), names
        assert any(n.endswith("/main_melody.mid") for n in names), names
        assert any(n.endswith("/counter_melody.mid") for n in names), names
        assert any(n.endswith("/pad.mid") for n in names), names
        assert any(n.endswith("/texture.mid") for n in names), names
        assert any(n.endswith("/drums.mid") for n in names), names
        assert any(n.endswith("_combined.mid") for n in names), names
        # Every .mid parses with mido
        for n in names:
            if n.endswith(".mid"):
                data = zf.read(n)
                mf = mido.MidiFile(file=io.BytesIO(data))
                assert len(mf.tracks) >= 1
        # drums.mid specifically: note_ons on channel 9
        drum_data = zf.read([n for n in names if n.endswith("/drums.mid")][0])
        drum_mf = mido.MidiFile(file=io.BytesIO(drum_data))
        ch9 = [m for t in drum_mf.tracks for m in t
               if m.type == "note_on" and getattr(m, "channel", None) == 9]
        assert len(ch9) > 0, "drums.mid missing channel-9 notes"

    def test_zip_excludes_empty_drums(self, client):
        p = _generate(client, drums_enabled=False)
        r = client.get(f"{BASE_URL}/api/midi-zip/{p['id']}", timeout=30)
        assert r.status_code == 200
        zf = zipfile.ZipFile(io.BytesIO(r.content))
        names = zf.namelist()
        assert not any(n.endswith("/drums.mid") for n in names), f"drums.mid should be absent: {names}"

    def test_zip_not_found(self, client):
        r = client.get(f"{BASE_URL}/api/midi-zip/does-not-exist", timeout=15)
        assert r.status_code == 404
