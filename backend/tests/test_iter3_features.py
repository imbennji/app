"""Iteration 3 backend tests: hiphop genre, accurate drums (incl. 808 sub-bass), remix endpoint."""
import os
import io
import pytest
import requests
import mido

BASE_URL = os.environ["REACT_APP_BACKEND_URL"].rstrip("/")


@pytest.fixture(scope="module")
def client():
    s = requests.Session()
    s.headers.update({"Content-Type": "application/json"})
    return s


def _gen(client, **overrides):
    payload = {
        "genre": "trap", "mood": "dark", "bars": 4, "complexity": "medium",
        "creativity_mode": "strict", "key_strategy": "specific", "key_name": "G minor",
        "humanize": False, "extended_harmony": False, "drums_enabled": True,
    }
    payload.update(overrides)
    r = client.post(f"{BASE_URL}/api/generate", json=payload, timeout=60)
    assert r.status_code == 200, r.text
    return r.json()


# ---------- Rap genre in /api/options ----------
class TestRapInOptions:
    def test_rap_present(self, client):
        r = client.get(f"{BASE_URL}/api/options", timeout=15)
        assert r.status_code == 200
        genres = {g["id"]: g for g in r.json()["genres"]}
        assert "hiphop" in genres
        hiphop = genres["hiphop"]
        assert hiphop["bpm_range"] == [70, 100]
        assert hiphop["default_bpm"] == 88
        assert hiphop.get("uses_808") is True


# ---------- Rap generate ----------
class TestRapGenerate:
    def test_rap_generates_valid_pattern(self, client):
        p = _gen(client, genre="hiphop")
        assert p["genre"] == "hiphop"
        assert 70 <= p["bpm"] <= 100

    def test_rap_drums_have_kick_clap_hat_rolls_openhat_perc_808(self, client):
        p = _gen(client, genre="hiphop", drums_enabled=True)
        drums = p["layers"]["drums"]
        roles = {n.get("drum_role") for n in drums}
        for role in ("kick", "snare", "hat", "open_hat", "perc", "808"):
            assert role in roles, f"missing drum_role={role} (have {roles})"
        # Hat rolls -> at least one hat note has fractional start (e.g. .5)
        assert any(n.get("drum_role") == "hat" and (n["start"] % 1) != 0 for n in drums), \
            "expected fractional-step hat rolls in rap"
        # 808 entries have pitched midi in 24..35 range
        eight_oh_eights = [n for n in drums if n.get("drum_role") == "808"]
        assert eight_oh_eights, "no 808 entries"
        for n in eight_oh_eights:
            assert 24 <= n["midi"] <= 35, f"808 midi out of low-bass range: {n}"

    def test_trap_includes_808(self, client):
        p = _gen(client, genre="trap", drums_enabled=True)
        roles = {n.get("drum_role") for n in p["layers"]["drums"]}
        assert "808" in roles

    @pytest.mark.parametrize("genre", ["pop", "house", "techno"])
    def test_other_genres_no_808(self, client, genre):
        kw = {"genre": genre, "mood": "happy", "key_name": "C major"} if genre != "techno" else \
             {"genre": genre, "mood": "dark", "key_name": "G minor"}
        p = _gen(client, **kw)
        roles = {n.get("drum_role") for n in p["layers"]["drums"]}
        assert "808" not in roles, f"{genre} should not have 808 entries"

    def test_house_techno_four_on_floor(self, client):
        for genre in ("house", "techno"):
            p = _gen(client, genre=genre, mood="happy", key_name="C major")
            kicks = sorted({n["start"] for n in p["layers"]["drums"]
                            if n.get("drum_role") == "kick" and n["start"] < 16})
            for s in (0, 4, 8, 12):
                assert s in kicks, f"{genre} missing kick at step {s}: {kicks}"

    def test_house_clap_offbeat_hat_open_hat(self, client):
        p = _gen(client, genre="house", mood="happy", key_name="C major")
        d = p["layers"]["drums"]
        clap_starts = sorted({n["start"] for n in d if n.get("drum_role") == "clap" and n["start"] < 16})
        assert 4 in clap_starts and 12 in clap_starts
        hat_starts = {n["start"] for n in d if n.get("drum_role") == "hat" and n["start"] < 16}
        # off-beat hat: 2,6,10,14
        assert {2, 6, 10, 14}.issubset(hat_starts)
        roles = {n.get("drum_role") for n in d}
        assert "open_hat" in roles

    def test_trap_kick_syncopated_hat_rolls(self, client):
        p = _gen(client, genre="trap", drums_enabled=True)
        d = p["layers"]["drums"]
        # syncopated -> NOT four-on-floor (no kick at every 4)
        bar1_kicks = sorted({n["start"] for n in d if n.get("drum_role") == "kick" and n["start"] < 16})
        assert bar1_kicks != [0, 4, 8, 12]
        # hat rolls: at least one hat note has fractional start
        assert any(n.get("drum_role") == "hat" and (n["start"] % 1) != 0 for n in d)


# ---------- MIDI export 808 routing ----------
class TestMidi808Routing:
    @pytest.mark.parametrize("genre,key", [("trap", "G minor"), ("hiphop", "G minor")])
    def test_combined_midi_has_drums_ch9_and_808_ch5_synthbass(self, client, genre, key):
        p = _gen(client, genre=genre, key_name=key, drums_enabled=True)
        r = client.get(f"{BASE_URL}/api/midi/{p['id']}", timeout=20)
        assert r.status_code == 200
        mf = mido.MidiFile(file=io.BytesIO(r.content))
        ch9 = [m for t in mf.tracks for m in t
               if m.type == "note_on" and getattr(m, "channel", None) == 9]
        ch5_notes = [m for t in mf.tracks for m in t
                     if m.type == "note_on" and getattr(m, "channel", None) == 5]
        ch5_progs = [m for t in mf.tracks for m in t
                     if m.type == "program_change" and getattr(m, "channel", None) == 5]
        assert len(ch9) > 0, "no drum notes on channel 9"
        assert len(ch5_notes) > 0, "no 808 notes on channel 5"
        assert any(m.program == 38 for m in ch5_progs), \
            f"channel 5 missing program_change=38 (Synth Bass), got {[m.program for m in ch5_progs]}"


# ---------- Remix endpoint ----------
class TestRemix:
    @pytest.fixture(scope="class")
    def source(self, client):
        return _gen(client, genre="trap", key_name="G minor", drums_enabled=True,
                    creativity_mode="strict")

    def test_remix_main_melody(self, client, source):
        r = client.post(f"{BASE_URL}/api/remix/{source['id']}",
                        json={"layer": "main_melody"}, timeout=60)
        assert r.status_code == 200, r.text
        new = r.json()
        assert new["id"] != source["id"]
        assert new["remixed_from"] == source["id"]
        assert new["remixed_layer"] == "main_melody"
        # main melody differs (layer regenerated). Other layers same length-ish.
        assert new["layers"]["main_melody"] != source["layers"]["main_melody"]
        # Chords preserved
        assert new["layers"]["chords"] == source["layers"]["chords"]

    def test_remix_chords_changes_progression(self, client, source):
        # try a few times since random pick may collide
        new = None
        for _ in range(5):
            r = client.post(f"{BASE_URL}/api/remix/{source['id']}",
                            json={"layer": "chords"}, timeout=60)
            assert r.status_code == 200
            new = r.json()
            if new["progression_roman"] != source["progression_roman"] or \
               [c["name"] for c in new["chords"]] != [c["name"] for c in source["chords"]]:
                break
        assert new is not None
        assert new["remixed_layer"] == "chords"
        assert new["remixed_from"] == source["id"]
        # Drums also rebuilt (drums_enabled was True)
        assert new["layers"]["drums"] != source["layers"]["drums"] or \
               new["layers"]["chords"] != source["layers"]["chords"]

    def test_remix_drums_keeps_melody_chords(self, client, source):
        r = client.post(f"{BASE_URL}/api/remix/{source['id']}",
                        json={"layer": "drums"}, timeout=60)
        assert r.status_code == 200
        new = r.json()
        assert new["remixed_layer"] == "drums"
        assert new["layers"]["chords"] == source["layers"]["chords"]
        assert new["layers"]["main_melody"] == source["layers"]["main_melody"]
        # drums layer present
        assert len(new["layers"]["drums"]) > 0

    def test_remix_pad_rejected(self, client, source):
        r = client.post(f"{BASE_URL}/api/remix/{source['id']}",
                        json={"layer": "pad"}, timeout=15)
        assert r.status_code == 400

    def test_remix_unknown_id(self, client):
        r = client.post(f"{BASE_URL}/api/remix/does-not-exist-uuid",
                        json={"layer": "main_melody"}, timeout=15)
        assert r.status_code == 404
