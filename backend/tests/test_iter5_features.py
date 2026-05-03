"""Iteration 5 tests: simplified piano+guitar instruments, love mood, flat-key chord spelling."""
import os
import pytest
import requests

BASE_URL = os.environ.get("REACT_APP_BACKEND_URL", "").rstrip("/")

EXPECTED_INSTRUMENTS = {"piano", "electric_piano", "rhodes", "guitar_acoustic", "guitar_clean"}
REMOVED_INSTRUMENTS = {"bell", "synth_pluck", "synth_lead", "synth_keys"}


@pytest.fixture(scope="module")
def api():
    s = requests.Session()
    s.headers.update({"Content-Type": "application/json"})
    return s


# --- /api/options -----------------------------------------------------------

class TestOptions:
    def test_options_status(self, api):
        r = api.get(f"{BASE_URL}/api/options")
        assert r.status_code == 200

    def test_instruments_simplified(self, api):
        r = api.get(f"{BASE_URL}/api/options").json()
        ids = {i["id"] for i in r["instruments"]}
        assert ids == EXPECTED_INSTRUMENTS, f"unexpected instruments: {ids}"
        assert not (ids & REMOVED_INSTRUMENTS)

    def test_instruments_have_family_and_preset(self, api):
        r = api.get(f"{BASE_URL}/api/options").json()
        for inst in r["instruments"]:
            assert inst.get("family") in {"piano", "guitar"}, inst
            assert inst.get("melody_preset") in {"bell", "pluck"}, inst
            # piano family -> bell, guitar family -> pluck
            if inst["family"] == "piano":
                assert inst["melody_preset"] == "bell"
            else:
                assert inst["melody_preset"] == "pluck"

    def test_moods_include_love(self, api):
        r = api.get(f"{BASE_URL}/api/options").json()
        moods = set(r["moods"])
        for m in ["sad", "dark", "happy", "love", "ambient", "aggressive"]:
            assert m in moods, f"missing mood: {m}"

    def test_genre_instruments_only_piano_guitar(self, api):
        r = api.get(f"{BASE_URL}/api/options").json()
        for g in r["genres"]:
            for inst_id in g.get("instruments", []):
                assert inst_id in EXPECTED_INSTRUMENTS, f"{g['id']} references removed instrument {inst_id}"


# --- love mood --------------------------------------------------------------

LOVE_MAJOR = {("I", "vi", "IV", "V"), ("IV", "V", "iii", "vi"), ("I", "V", "vi", "iii")}
LOVE_MINOR = {("i", "VI", "iv", "V"), ("i", "iv", "VII", "III"), ("VI", "III", "i", "iv")}
LOVE_KEYS = {"D minor", "A minor", "C# minor", "E minor", "A major", "F major", "E major"}


class TestLoveMood:
    def test_love_generate_mood_strategy(self, api):
        r = api.post(f"{BASE_URL}/api/generate", json={
            "genre": "pop", "mood": "love", "key_strategy": "mood", "bars": 4,
            "creativity_mode": "strict",
        })
        assert r.status_code == 200, r.text
        data = r.json()
        assert data["mood"] == "love"
        assert data["key"] in LOVE_KEYS, f"love mood picked non-love key: {data['key']}"
        rp = tuple(data["progression_roman"])
        assert rp in LOVE_MAJOR or rp in LOVE_MINOR, f"not a love progression: {rp}"

    def test_love_f_major_uses_major_progression(self, api):
        r = api.post(f"{BASE_URL}/api/generate", json={
            "genre": "pop", "mood": "love", "key_strategy": "specific",
            "key_name": "F major", "bars": 4, "creativity_mode": "strict",
        })
        assert r.status_code == 200, r.text
        data = r.json()
        assert data["key"] == "F major"
        assert tuple(data["progression_roman"]) in LOVE_MAJOR

    def test_love_a_minor_uses_minor_progression(self, api):
        r = api.post(f"{BASE_URL}/api/generate", json={
            "genre": "pop", "mood": "love", "key_strategy": "specific",
            "key_name": "A minor", "bars": 4, "creativity_mode": "strict",
        })
        assert r.status_code == 200, r.text
        data = r.json()
        assert tuple(data["progression_roman"]) in LOVE_MINOR


# --- Instrument family driven main_melody -----------------------------------

class TestMainMelodyByFamily:
    def test_guitar_clean_gives_pluck_lead(self, api):
        r = api.post(f"{BASE_URL}/api/generate", json={
            "genre": "pop", "mood": "happy", "key_strategy": "specific",
            "key_name": "C major", "bars": 4, "creativity_mode": "strict",
            "instrument": "guitar_clean",
        })
        assert r.status_code == 200, r.text
        data = r.json()
        assert data["instrument"] == "guitar_clean"
        mm = data["sound_design"]["main_melody"]
        assert mm["type"] == "guitar pluck lead"
        desc = (mm.get("tone", "") + " " + mm.get("texture", "")).lower()
        assert ("warm" in desc) or ("woody" in desc) or ("plucked" in desc)

    def test_guitar_acoustic_gives_pluck_lead(self, api):
        r = api.post(f"{BASE_URL}/api/generate", json={
            "genre": "pop", "mood": "happy", "key_strategy": "specific",
            "key_name": "C major", "bars": 4, "creativity_mode": "strict",
            "instrument": "guitar_acoustic",
        })
        assert r.status_code == 200
        assert r.json()["sound_design"]["main_melody"]["type"] == "guitar pluck lead"

    def test_piano_gives_bell_lead(self, api):
        r = api.post(f"{BASE_URL}/api/generate", json={
            "genre": "pop", "mood": "happy", "key_strategy": "specific",
            "key_name": "C major", "bars": 4, "creativity_mode": "strict",
            "instrument": "piano",
        })
        assert r.status_code == 200, r.text
        data = r.json()
        assert data["instrument"] == "piano"
        mm = data["sound_design"]["main_melody"]
        assert mm["type"] == "soft bell lead"
        desc = (mm.get("tone", "") + " " + mm.get("texture", "")).lower()
        assert ("bright" in desc) or ("crystalline" in desc)

    def test_rhodes_chords_and_bell_melody(self, api):
        r = api.post(f"{BASE_URL}/api/generate", json={
            "genre": "hiphop", "mood": "sad", "key_strategy": "specific",
            "key_name": "A minor", "bars": 4, "creativity_mode": "strict",
            "instrument": "rhodes",
        })
        assert r.status_code == 200, r.text
        sd = r.json()["sound_design"]
        assert sd["chords"]["type"] == "rhodes"
        assert sd["main_melody"]["type"] == "soft bell lead"


# --- Flat vs sharp chord spelling -------------------------------------------

class TestChordSpelling:
    def _chord_names(self, data):
        return [c["name"] for c in data["chords"]]

    def test_f_major_uses_flats(self, api):
        # F major: IV = Bb. Must not have A#.
        r = api.post(f"{BASE_URL}/api/generate", json={
            "genre": "pop", "mood": "happy", "key_strategy": "specific",
            "key_name": "F major", "bars": 4, "creativity_mode": "strict",
        })
        assert r.status_code == 200, r.text
        names = self._chord_names(r.json())
        joined = " ".join(names)
        assert "A#" not in joined, f"F major should not contain A#: {names}"
        # Try multiple progressions; at least one scenario — IV of F is Bb. Generate a few times
        seen_bb = "Bb" in joined
        if not seen_bb:
            # Attempt a progression that includes IV
            for _ in range(6):
                r = api.post(f"{BASE_URL}/api/generate", json={
                    "genre": "pop", "mood": "happy", "key_strategy": "specific",
                    "key_name": "F major", "bars": 4, "creativity_mode": "strict",
                })
                names = self._chord_names(r.json())
                if "Bb" in " ".join(names):
                    seen_bb = True
                    break
                assert "A#" not in " ".join(names)
        assert seen_bb, "expected Bb to appear in an F major progression"

    def test_g_minor_uses_flats(self, api):
        # G minor: should have Bb, Eb somewhere. Should NOT have A# or D#.
        seen_flat = False
        for _ in range(8):
            r = api.post(f"{BASE_URL}/api/generate", json={
                "genre": "pop", "mood": "sad", "key_strategy": "specific",
                "key_name": "G minor", "bars": 4, "creativity_mode": "strict",
            })
            assert r.status_code == 200
            names = self._chord_names(r.json())
            joined = " ".join(names)
            assert "A#" not in joined, f"G minor should not contain A#: {names}"
            assert "D#" not in joined, f"G minor should not contain D#: {names}"
            if "Bb" in joined or "Eb" in joined:
                seen_flat = True
        assert seen_flat, "expected Bb or Eb across G minor generations"

    def test_f_sharp_minor_uses_sharps(self, api):
        r = api.post(f"{BASE_URL}/api/generate", json={
            "genre": "pop", "mood": "sad", "key_strategy": "specific",
            "key_name": "F# minor", "bars": 4, "creativity_mode": "strict",
        })
        assert r.status_code == 200, r.text
        names = self._chord_names(r.json())
        joined = " ".join(names)
        # F# minor is a sharp key — chord names should not contain flats like Gb/Db
        assert "Gb" not in joined, f"F# minor should use sharps, not Gb: {names}"
        # F#m should appear as the tonic at least once (roman 'i' chord name)
        assert any("F#" in n for n in names), f"expected F# somewhere: {names}"


# --- Invalid instrument fallback --------------------------------------------

class TestInvalidInstrumentFallback:
    def test_bell_falls_back_to_genre_default(self, api):
        # `bell` is no longer in any GENRE_INSTRUMENTS list → server falls back
        r = api.post(f"{BASE_URL}/api/generate", json={
            "genre": "pop", "mood": "happy", "key_strategy": "specific",
            "key_name": "C major", "bars": 4, "creativity_mode": "strict",
            "instrument": "bell",
        })
        assert r.status_code == 200, r.text
        data = r.json()
        assert data["instrument"] in EXPECTED_INSTRUMENTS
        assert data["instrument"] != "bell"

    def test_synth_pluck_falls_back(self, api):
        r = api.post(f"{BASE_URL}/api/generate", json={
            "genre": "trap", "mood": "dark", "key_strategy": "specific",
            "key_name": "F# minor", "bars": 4, "creativity_mode": "strict",
            "instrument": "synth_pluck",
        })
        assert r.status_code == 200
        assert r.json()["instrument"] in EXPECTED_INSTRUMENTS
