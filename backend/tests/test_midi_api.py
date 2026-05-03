"""Backend tests for MIDI Melody & Chord Progression Generator API.

Covers: /api/options, /api/generate (all creativity modes + edge cases),
/api/history (list/item/delete), /api/midi/{id} (file download + mido parse).
"""
import os
import io
import base64
import pytest
import requests
import mido

BASE_URL = os.environ["REACT_APP_BACKEND_URL"].rstrip("/")

# Track ids created across tests for downstream coverage/cleanup
CREATED_IDS: list[str] = []


@pytest.fixture(scope="module")
def client():
    s = requests.Session()
    s.headers.update({"Content-Type": "application/json"})
    return s


# ---------------------- /api/options ----------------------
class TestOptions:
    def test_options_returns_all_metadata(self, client):
        r = client.get(f"{BASE_URL}/api/options", timeout=15)
        assert r.status_code == 200
        data = r.json()
        for key in ("genres", "keys", "moods", "complexities", "creativity_modes", "bar_options"):
            assert key in data, f"missing key: {key}"
        genre_ids = {g["id"] for g in data["genres"]}
        assert {"trap", "pop", "house", "techno"}.issubset(genre_ids)
        assert data["bar_options"] == [4, 8]
        assert set(data["creativity_modes"]) == {"strict", "balanced", "creative"}
        assert {"sad", "dark", "happy", "ambient", "aggressive"}.issubset(set(data["moods"]))


# ---------------------- /api/generate ----------------------
def _assert_pattern_schema(p, expected_bars=4, expected_mode=None):
    for k in ("id", "bpm", "genre", "key", "scale_type", "emotion", "mood",
             "bars", "complexity", "progression_roman", "chords", "layers",
             "sound_design", "midi_base64", "creativity_mode"):
        assert k in p, f"missing field: {k}"
    assert p["bars"] == expected_bars
    if expected_mode:
        assert p["creativity_mode"] == expected_mode
    # chords: 4 entries when bars=4, 8 when bars=8 (one per bar)
    assert len(p["chords"]) == expected_bars
    for c in p["chords"]:
        assert "name" in c and "degree" in c and "midi_notes" in c and "bar" in c
        assert isinstance(c["midi_notes"], list) and len(c["midi_notes"]) >= 3
    # 5 layers
    for layer in ("chords", "main_melody", "counter_melody", "pad", "texture"):
        assert layer in p["layers"], f"missing layer {layer}"
        for n in p["layers"][layer]:
            for key in ("midi", "start", "duration", "velocity"):
                assert key in n
    # sound_design has all 5 layers
    for layer in ("chords", "main_melody", "counter_melody", "pad", "texture"):
        sd = p["sound_design"][layer]
        for k in ("type", "tone", "texture", "role"):
            assert k in sd and isinstance(sd[k], str) and sd[k]
    # midi_base64 decodable to valid midi
    midi_bytes = base64.b64decode(p["midi_base64"])
    mf = mido.MidiFile(file=io.BytesIO(midi_bytes))
    assert len(mf.tracks) >= 2  # tempo + at least one layer


class TestGenerateStrict:
    def test_strict_mode_basic(self, client):
        payload = {
            "genre": "trap", "key_name": "F# minor", "mood": "dark",
            "bars": 4, "complexity": "medium", "humanize": True,
            "creativity_mode": "strict", "key_strategy": "specific",
        }
        r = client.post(f"{BASE_URL}/api/generate", json=payload, timeout=30)
        assert r.status_code == 200, r.text
        p = r.json()
        _assert_pattern_schema(p, expected_bars=4, expected_mode="strict")
        assert p["genre"] == "trap"
        assert p["key"] == "F# minor"
        assert 130 <= p["bpm"] <= 170
        # Strict: no AI used, all layers populated via rules
        for layer in ("chords", "main_melody", "counter_melody", "pad", "texture"):
            assert len(p["layers"][layer]) > 0, f"empty layer {layer}"
        CREATED_IDS.append(p["id"])

    def test_generate_bars_8(self, client):
        payload = {"genre": "pop", "mood": "happy", "bars": 8,
                   "creativity_mode": "strict", "key_name": "C major"}
        r = client.post(f"{BASE_URL}/api/generate", json=payload, timeout=30)
        assert r.status_code == 200
        p = r.json()
        _assert_pattern_schema(p, expected_bars=8, expected_mode="strict")
        CREATED_IDS.append(p["id"])

    def test_generate_key_strategy_mood(self, client):
        payload = {"genre": "techno", "mood": "dark", "bars": 4,
                   "creativity_mode": "strict", "key_strategy": "mood"}
        r = client.post(f"{BASE_URL}/api/generate", json=payload, timeout=30)
        assert r.status_code == 200
        p = r.json()
        assert p["mood"] == "dark"
        # Key should be one that includes 'dark' mood
        CREATED_IDS.append(p["id"])

    def test_generate_key_strategy_random(self, client):
        payload = {"genre": "house", "mood": "happy", "bars": 4,
                   "creativity_mode": "strict", "key_strategy": "random"}
        r = client.post(f"{BASE_URL}/api/generate", json=payload, timeout=30)
        assert r.status_code == 200
        p = r.json()
        assert p["key"]
        CREATED_IDS.append(p["id"])

    def test_generate_house_humanize_false_swing(self, client):
        payload = {"genre": "house", "mood": "happy", "bars": 4,
                   "creativity_mode": "strict", "key_name": "C major",
                   "humanize": False, "swing": 0.2}
        r = client.post(f"{BASE_URL}/api/generate", json=payload, timeout=30)
        assert r.status_code == 200
        p = r.json()
        assert p["humanize"] is False
        assert p["swing"] >= 0.2
        assert 120 <= p["bpm"] <= 130
        CREATED_IDS.append(p["id"])


class TestGenerateAI:
    def test_balanced_mode(self, client):
        payload = {"genre": "trap", "mood": "dark", "bars": 4,
                   "creativity_mode": "balanced", "key_name": "F# minor"}
        r = client.post(f"{BASE_URL}/api/generate", json=payload, timeout=60)
        assert r.status_code == 200, r.text
        p = r.json()
        _assert_pattern_schema(p, 4, "balanced")
        assert len(p["layers"]["main_melody"]) > 0
        CREATED_IDS.append(p["id"])

    def test_creative_mode(self, client):
        payload = {"genre": "pop", "mood": "happy", "bars": 4,
                   "creativity_mode": "creative", "key_name": "C major"}
        r = client.post(f"{BASE_URL}/api/generate", json=payload, timeout=90)
        assert r.status_code == 200, r.text
        p = r.json()
        _assert_pattern_schema(p, 4, "creative")
        assert len(p["layers"]["main_melody"]) > 0
        assert len(p["layers"]["counter_melody"]) > 0
        # Sound design: at minimum valid structure (may be AI or default)
        for layer in ("chords", "main_melody", "counter_melody", "pad", "texture"):
            assert p["sound_design"][layer]["type"]
        CREATED_IDS.append(p["id"])


# ---------------------- validation errors ----------------------
class TestValidation:
    def test_invalid_genre(self, client):
        r = client.post(f"{BASE_URL}/api/generate",
                        json={"genre": "jazz", "mood": "dark"}, timeout=15)
        assert r.status_code == 400

    def test_invalid_mood(self, client):
        r = client.post(f"{BASE_URL}/api/generate",
                        json={"genre": "trap", "mood": "chill"}, timeout=15)
        assert r.status_code == 400

    def test_invalid_bars(self, client):
        r = client.post(f"{BASE_URL}/api/generate",
                        json={"genre": "trap", "mood": "dark", "bars": 5}, timeout=15)
        assert r.status_code == 400

    def test_invalid_complexity(self, client):
        r = client.post(f"{BASE_URL}/api/generate",
                        json={"genre": "trap", "mood": "dark", "complexity": "insane"}, timeout=15)
        assert r.status_code == 400

    def test_invalid_creativity_mode(self, client):
        r = client.post(f"{BASE_URL}/api/generate",
                        json={"genre": "trap", "mood": "dark",
                              "creativity_mode": "wild"}, timeout=15)
        assert r.status_code == 400

    def test_unknown_key(self, client):
        r = client.post(f"{BASE_URL}/api/generate",
                        json={"genre": "trap", "mood": "dark",
                              "key_name": "Z flat", "key_strategy": "specific",
                              "creativity_mode": "strict"}, timeout=15)
        assert r.status_code == 400


# ---------------------- history & midi ----------------------
class TestHistoryAndMidi:
    def test_history_list(self, client):
        # ensure we have at least one
        if not CREATED_IDS:
            r = client.post(f"{BASE_URL}/api/generate",
                            json={"genre": "trap", "mood": "dark", "bars": 4,
                                  "creativity_mode": "strict",
                                  "key_name": "F# minor"}, timeout=30)
            assert r.status_code == 200
            CREATED_IDS.append(r.json()["id"])
        r = client.get(f"{BASE_URL}/api/history?limit=10", timeout=15)
        assert r.status_code == 200
        lst = r.json()
        assert isinstance(lst, list)
        assert len(lst) >= 1
        ids = {d["id"] for d in lst}
        assert any(i in ids for i in CREATED_IDS)
        # Ensure layers/midi_base64 are NOT in list endpoint (server excludes them)
        assert "layers" not in lst[0]
        assert "midi_base64" not in lst[0]

    def test_history_item(self, client):
        assert CREATED_IDS, "no patterns created"
        pid = CREATED_IDS[0]
        r = client.get(f"{BASE_URL}/api/history/{pid}", timeout=15)
        assert r.status_code == 200
        p = r.json()
        assert p["id"] == pid
        assert "layers" in p and len(p["layers"]) == 6  # +drums in iter2
        assert "midi_base64" in p

    def test_history_item_not_found(self, client):
        r = client.get(f"{BASE_URL}/api/history/does-not-exist-xyz", timeout=15)
        assert r.status_code == 404

    def test_midi_download(self, client):
        assert CREATED_IDS
        pid = CREATED_IDS[0]
        r = client.get(f"{BASE_URL}/api/midi/{pid}", timeout=15)
        assert r.status_code == 200
        assert r.headers.get("content-type", "").startswith("audio/midi")
        assert "attachment" in r.headers.get("content-disposition", "").lower()
        # Parse with mido
        mf = mido.MidiFile(file=io.BytesIO(r.content))
        assert len(mf.tracks) >= 2
        note_on_count = sum(1 for t in mf.tracks for m in t if m.type == "note_on")
        assert note_on_count > 0

    def test_midi_not_found(self, client):
        r = client.get(f"{BASE_URL}/api/midi/nope-nope", timeout=15)
        assert r.status_code == 404

    def test_delete_pattern(self, client):
        # Create a throwaway one to delete
        r = client.post(f"{BASE_URL}/api/generate",
                        json={"genre": "techno", "mood": "dark", "bars": 4,
                              "creativity_mode": "strict",
                              "key_name": "A minor"}, timeout=30)
        assert r.status_code == 200
        pid = r.json()["id"]
        d = client.delete(f"{BASE_URL}/api/history/{pid}", timeout=15)
        assert d.status_code == 200
        assert d.json().get("deleted") is True
        # Verify removed
        g = client.get(f"{BASE_URL}/api/history/{pid}", timeout=15)
        assert g.status_code == 404

    def test_delete_not_found(self, client):
        r = client.delete(f"{BASE_URL}/api/history/not-a-real-id", timeout=15)
        assert r.status_code == 404
