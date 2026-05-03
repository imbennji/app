"""Iter 8 refactor sanity tests: generate() helpers + remix paths still work."""
import os
import requests


def _base():
    url = os.environ.get("REACT_APP_BACKEND_URL")
    if not url:
        with open("/app/frontend/.env") as f:
            for ln in f:
                if ln.startswith("REACT_APP_BACKEND_URL="):
                    url = ln.split("=", 1)[1].strip()
                    break
    return url.rstrip("/") + "/api"


BASE = _base()


def _default_gen_payload(**kw):
    p = {
        "genre": "trap", "key_strategy": "specific", "key_name": "F# minor",
        "mood": "dark", "bars": 4, "complexity": "medium",
        "humanize": True, "swing": 0, "creativity_mode": "strict",
        "drums_enabled": True,
    }
    p.update(kw)
    return p


# -- /api/generate default strict path (no LLM) --
class TestGenerateStrict:
    def test_generate_default_strict_schema(self):
        r = requests.post(f"{BASE}/generate", json=_default_gen_payload(), timeout=60)
        assert r.status_code == 200, r.text
        p = r.json()
        # basic fields
        assert p["id"] and isinstance(p["id"], str)
        assert p["genre"] == "trap"
        assert p["key"] == "F# minor"
        assert p["bars"] == 4
        assert p["complexity"] == "medium"
        # layers shape
        layers = p["layers"]
        for k in ("chords", "main_melody", "counter_melody", "pad", "texture", "drums"):
            assert k in layers, f"missing layer {k}"
            assert isinstance(layers[k], list)
        # non-empty primary layers
        assert len(layers["chords"]) > 0
        assert len(layers["main_melody"]) > 0
        assert len(layers["drums"]) >= 50, f"trap drum count {len(layers['drums'])} < 50"
        # sound design blobs
        assert isinstance(p["sound_design"], dict) and p["sound_design"]
        assert isinstance(p["drum_sound_design"], dict) and p["drum_sound_design"]
        # chords array present
        assert isinstance(p["chords"], list) and len(p["chords"]) > 0

    def test_generate_balanced_creativity_mode(self):
        # balanced triggers AI main melody path; should still return valid pattern even if AI fails (fallback to rule)
        r = requests.post(
            f"{BASE}/generate",
            json=_default_gen_payload(creativity_mode="balanced"),
            timeout=90,
        )
        assert r.status_code == 200, r.text
        p = r.json()
        assert len(p["layers"]["main_melody"]) > 0
        assert len(p["layers"]["drums"]) >= 50


# -- /api/remix/{id} remix paths --
class TestRemix:
    def test_remix_drums_still_works(self):
        r = requests.post(f"{BASE}/generate", json=_default_gen_payload(), timeout=60)
        src = r.json()
        rr = requests.post(f"{BASE}/remix/{src['id']}", json={"layer": "drums"}, timeout=60)
        assert rr.status_code == 200, rr.text
        new_p = rr.json()
        assert new_p["id"] != src["id"]
        assert new_p["remixed_layer"] == "drums"
        assert new_p["remixed_from"] == src["id"]
        assert len(new_p["layers"]["drums"]) > 0
        # non-remixed layers preserved
        assert new_p["layers"]["main_melody"] == src["layers"]["main_melody"]
        assert new_p["layers"]["chords"] == src["layers"]["chords"]

    def test_remix_chords_cascades(self):
        r = requests.post(f"{BASE}/generate", json=_default_gen_payload(), timeout=60)
        src = r.json()
        rr = requests.post(f"{BASE}/remix/{src['id']}", json={"layer": "chords"}, timeout=60)
        assert rr.status_code == 200, rr.text
        new_p = rr.json()
        # chord-dependent layers must all be rebuilt (i.e. present & non-empty)
        assert len(new_p["layers"]["chords"]) > 0
        assert len(new_p["layers"]["pad"]) > 0
        assert len(new_p["layers"]["texture"]) > 0
        assert len(new_p["layers"]["drums"]) > 0
        assert new_p["remixed_layer"] == "chords"
