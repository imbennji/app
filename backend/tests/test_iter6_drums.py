"""Iter 6 tests: probabilistic drum generator, bar fills, drum_sound_design."""
import os
import io
import base64
import pytest
import requests
import mido

def _read_frontend_env():
    try:
        with open("/app/frontend/.env") as f:
            for line in f:
                if line.startswith("REACT_APP_BACKEND_URL="):
                    return line.split("=", 1)[1].strip()
    except FileNotFoundError:
        pass
    return None

BASE = (os.environ.get("REACT_APP_BACKEND_URL") or _read_frontend_env()).rstrip("/") + "/api"


def _gen(**kw):
    payload = {
        "genre": "trap", "key_strategy": "specific", "key_name": "F# minor",
        "mood": "dark", "bars": 4, "complexity": "medium",
        "humanize": False, "swing": 0, "creativity_mode": "strict",
        "drums_enabled": True,
    }
    payload.update(kw)
    r = requests.post(f"{BASE}/generate", json=payload, timeout=60)
    assert r.status_code == 200, r.text
    return r.json()


# --- drum_sound_design field ---
class TestDrumSoundDesign:
    def test_trap_has_808_key(self):
        p = _gen(genre="trap")
        sd = p["drum_sound_design"]
        for k in ("kick", "snare", "hat", "open_hat", "perc", "808"):
            assert k in sd, f"trap drum_sound_design missing {k}"
        assert sd["kick"]["type"] == "punchy 808 kick"
        for field in ("type", "tone", "role"):
            assert isinstance(sd["kick"][field], str) and sd["kick"][field]

    def test_house_kick_specific(self):
        p = _gen(genre="house", key_name="C major", mood="happy")
        assert p["drum_sound_design"]["kick"]["type"] == "deep round kick"
        assert "808" not in p["drum_sound_design"]

    def test_techno_kick_specific(self):
        p = _gen(genre="techno", key_name="A minor", mood="dark")
        assert p["drum_sound_design"]["kick"]["type"] == "deep heavy kick"

    def test_hiphop_has_808(self):
        p = _gen(genre="hiphop", key_name="A minor", mood="sad", bpm=88)
        assert "808" in p["drum_sound_design"]

    def test_pop_no_808(self):
        p = _gen(genre="pop", key_name="C major", mood="happy", bpm=110)
        assert "808" not in p["drum_sound_design"]


# --- Probabilistic variation ---
class TestVariation:
    def test_trap_drums_differ_across_calls(self):
        signatures = []
        for _ in range(5):
            p = _gen(genre="trap")
            kicks = [n["start"] for n in p["layers"]["drums"] if n.get("drum_role") == "kick"]
            signatures.append(tuple(sorted(kicks)))
        unique = len(set(signatures))
        assert unique >= 3, f"expected at least 3 distinct kick patterns out of 5, got {unique}: {signatures}"

    def test_trap_offgrid_kicks(self):
        # 10 runs to reliably observe off-grid bounce
        found_offgrid = False
        for _ in range(10):
            p = _gen(genre="trap")
            for n in p["layers"]["drums"]:
                if n.get("drum_role") == "kick":
                    frac = n["start"] - int(n["start"])
                    if abs(frac - 0.25) < 0.01 or abs(frac - 0.5) < 0.01 or abs(frac - 0.75) < 0.01:
                        found_offgrid = True
                        break
            if found_offgrid:
                break
        assert found_offgrid, "no off-grid (fractional) kick positions found across 10 trap generations"


# --- Per-genre rule enforcement ---
class TestGenreRules:
    def test_house_uses_clap_not_snare(self):
        p = _gen(genre="house", key_name="C major", mood="happy", bpm=124)
        drums = p["layers"]["drums"]
        # Backbeat positions (steps 4 & 12 in every bar) must be CLAPs, not snares
        for n in drums:
            pos_in_bar = n["start"] % 16
            if n.get("drum_role") in ("snare", "clap") and pos_in_bar in (4, 12):
                assert n["drum_role"] == "clap", (
                    f"house backbeat at {n['start']} should be clap, got {n['drum_role']}")
        roles = {n.get("drum_role") for n in drums}
        assert "clap" in roles, "house missing clap role"

    def test_house_hats_off_beat_only(self):
        p = _gen(genre="house", key_name="C major", mood="happy", bpm=124)
        hat_steps_in_bar = set()
        for n in p["layers"]["drums"]:
            if n.get("drum_role") == "hat":
                step = n["start"] % 16
                hat_steps_in_bar.add(step)
        # Verify no hats at on-beats 0,4,8,12 of ANY bar
        on_beats = {0, 4, 8, 12}
        overlap = hat_steps_in_bar & on_beats
        assert not overlap, f"house hats found on on-beats: {overlap}"
        # Should contain off-beats 2,6,10,14
        assert hat_steps_in_bar >= {2, 6, 10, 14}, f"house missing off-beat hats, got {hat_steps_in_bar}"

    def test_pop_kick_snare_positions(self):
        p = _gen(genre="pop", key_name="C major", mood="happy", bpm=110)
        # Look at bar 0 (not fill bar) — should have kicks at 0,8 and snares at 4,12
        bar0_kicks = sorted({n["start"] for n in p["layers"]["drums"]
                             if n.get("drum_role") == "kick" and n["start"] < 16})
        assert 0 in bar0_kicks and 8 in bar0_kicks, f"pop bar0 kicks missing 0/8: {bar0_kicks}"
        bar0_snares = sorted({n["start"] for n in p["layers"]["drums"]
                              if n.get("drum_role") == "snare" and n["start"] < 16})
        assert 4 in bar0_snares and 12 in bar0_snares, f"pop bar0 snares missing 4/12: {bar0_snares}"

    def test_techno_hats_1_16(self):
        # Run multiple times since hat density is probabilistic (16 or 32)
        for _ in range(5):
            p = _gen(genre="techno", key_name="A minor", mood="dark", bpm=128)
            bar0_hats = [n for n in p["layers"]["drums"]
                         if n.get("drum_role") == "hat" and n["start"] < 16]
            if len(bar0_hats) >= 16:
                return
        pytest.fail(f"techno should have >=16 hats/bar; last run had {len(bar0_hats)}")


# --- Bar fills ---
class TestBarFills:
    def test_bars4_last_bar_has_hat_roll(self):
        # fill bar = bar 3 (steps 48-63). Roll = multiple hats in the last beat with fractional positions
        for _ in range(5):
            p = _gen(genre="trap", bars=4)
            hats = [n["start"] for n in p["layers"]["drums"]
                    if n.get("drum_role") == "hat" and 48 <= n["start"] < 64]
            # Look for fractional (.5) positions in last 1/4 region
            has_frac = any((h - int(h)) > 0.01 for h in hats if h >= 48 + 12)
            if has_frac:
                return
        pytest.fail("no hat roll fractional positions found in bar 4 across 5 trap generations")

    def test_bars8_more_drums_than_4bar_replication(self):
        p4 = _gen(genre="trap", bars=4)
        p8 = _gen(genre="trap", bars=8)
        assert len(p8["layers"]["drums"]) > len(p4["layers"]["drums"])


# --- 808 behavior ---
class TestEightOhEight:
    def test_trap_808_follows_chord_root(self):
        p = _gen(genre="trap", bars=4)
        eo = [n for n in p["layers"]["drums"] if n.get("drum_role") == "808"]
        assert len(eo) >= 4, f"expected >=4 808 notes (one per bar, fills may add extras), got {len(eo)}"
        for n in eo:
            assert 24 <= n["midi"] <= 35, f"808 pitch {n['midi']} out of 24-35 range"


# --- Ghost notes ---
class TestGhostNotes:
    def test_hiphop_ghost_snare_velocities(self):
        # Aggregate across many runs since ghost notes are probabilistic
        seen_ghost = False
        for _ in range(8):
            p = _gen(genre="hiphop", key_name="A minor", mood="sad", bpm=88)
            snare_vels = [n["velocity"] for n in p["layers"]["drums"]
                          if n.get("drum_role") == "snare"]
            if any(v < 60 for v in snare_vels):
                seen_ghost = True
                break
        assert seen_ghost, "no ghost snare hits (vel<60) found across 8 hiphop generations"


# --- MIDI channel & parsing ---
class TestMidiFile:
    def test_midi_parses_and_channels(self):
        p = _gen(genre="trap", bars=4)
        r = requests.get(f"{BASE}/midi/{p['id']}", timeout=30)
        assert r.status_code == 200
        mf = mido.MidiFile(file=io.BytesIO(r.content))
        found_ch9 = False
        found_ch5 = False
        for track in mf.tracks:
            for msg in track:
                if msg.type == "note_on" and msg.velocity > 0:
                    if msg.channel == 9:
                        found_ch9 = True
                    if msg.channel == 5:
                        found_ch5 = True
        assert found_ch9, "no drum notes on channel 9"
        assert found_ch5, "no 808 notes on channel 5 (trap uses 808)"


# --- Remix regression ---
class TestRemixDrums:
    def test_remix_drums_layer(self):
        p = _gen(genre="trap", bars=4)
        r = requests.post(f"{BASE}/remix/{p['id']}", json={"layer": "drums"}, timeout=30)
        assert r.status_code == 200, r.text
        new_p = r.json()
        assert new_p["id"] != p["id"]
        assert new_p["remixed_layer"] == "drums"
        assert len(new_p["layers"]["drums"]) > 0
