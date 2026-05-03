"""Rule-based music theory engine: scales, chords, rhythm, layers."""
import random
from data import (
    NOTE_TO_SEMITONE, SCALE_INTERVALS, DEGREE_QUALITY, CHORD_INTERVALS,
    ROMAN_TO_DEGREE, KEYS, GENRES, PROGRESSIONS_MAJOR, PROGRESSIONS_MINOR,
    SEVENTH_FOR, DRUM_KEYS, GENRE_DRUM_RULES,
    SEMITONE_TO_NOTE, SEMITONE_TO_NOTE_FLAT,
)


def root_to_midi(root_name: str, octave: int = 4) -> int:
    """Convert root note name (e.g. 'F#') to MIDI number at given octave."""
    return 12 * (octave + 1) + NOTE_TO_SEMITONE[root_name]


def get_scale_notes(root_midi: int, scale_type: str, octaves: int = 2):
    """Return list of MIDI notes in the scale across `octaves`, starting from root_midi."""
    intervals = SCALE_INTERVALS[scale_type]
    notes = []
    for o in range(octaves):
        for i in intervals:
            notes.append(root_midi + 12 * o + i)
    return notes


def chord_from_roman(roman: str, key_root_midi: int, scale_type: str, octave_offset: int = 0, extended: bool = False, key_root_name: str = None):
    """Generate a triad (or 7th chord if extended=True) from a roman numeral.
    Returns dict {name, degree, midi_notes, quality}.
    """
    base = roman.replace("°", "").replace("dim", "")
    is_dim = "°" in roman or "dim" in roman
    degree = ROMAN_TO_DEGREE[base]
    intervals = SCALE_INTERVALS[scale_type]
    chord_root = key_root_midi + intervals[degree] + 12 * octave_offset

    quality = DEGREE_QUALITY[scale_type][degree]
    if is_dim:
        quality = "dim"

    is_upper = base[0].isupper()
    if is_upper and quality == "min":
        quality = "maj"
    elif not is_upper and quality == "maj":
        quality = "min"

    if extended:
        if degree == 4 and quality == "maj":
            quality = "dom7"
        else:
            quality = SEVENTH_FOR.get(quality, quality)

    triad = [chord_root + i for i in CHORD_INTERVALS[quality]]
    use_flats = key_root_name == "F" or (key_root_name in {"D", "G"} and scale_type == "minor")
    name = _chord_name(chord_root, quality, use_flats=use_flats)
    return {"name": name, "degree": roman, "quality": quality, "midi_notes": triad}


def _chord_name(root_midi: int, quality: str, use_flats: bool = False) -> str:
    notes = SEMITONE_TO_NOTE_FLAT if use_flats else SEMITONE_TO_NOTE
    note = notes[root_midi % 12]
    suffix = {
        "maj": "", "min": "m", "dim": "°",
        "maj7": "maj7", "min7": "m7", "dom7": "7", "m7b5": "m7b5",
    }[quality]
    return f"{note}{suffix}"


def apply_inversion(triad, inversion: int):
    """Rotate chord notes for smooth voice leading."""
    notes = list(triad)
    for _ in range(inversion):
        notes[0] += 12
        notes = sorted(notes)
    return notes


def smooth_progression(chords):
    """Apply inversions to minimize jumps between chord roots."""
    if not chords:
        return chords
    out = [chords[0]]
    for prev, curr in zip(chords, chords[1:]):
        prev_top = prev["midi_notes"][-1]
        best_inv, best_diff = 0, 999
        for inv in range(3):
            cand = apply_inversion(curr["midi_notes"], inv)
            # Bring within reasonable range of prev top
            while cand[0] > prev_top + 6:
                cand = [n - 12 for n in cand]
            while cand[0] < prev_top - 12:
                cand = [n + 12 for n in cand]
            diff = abs(cand[-1] - prev_top)
            if diff < best_diff:
                best_diff, best_inv = diff, inv
        new_notes = apply_inversion(curr["midi_notes"], best_inv)
        while new_notes[0] > prev_top + 6:
            new_notes = [n - 12 for n in new_notes]
        while new_notes[0] < prev_top - 12:
            new_notes = [n + 12 for n in new_notes]
        out.append({**curr, "midi_notes": new_notes, "inversion": best_inv})
    return out


def pick_progression(scale_type: str, mood: str):
    """Pick a 4-chord roman-numeral progression for mood + scale."""
    pool = (PROGRESSIONS_MAJOR if scale_type == "major" else PROGRESSIONS_MINOR)
    options = pool.get(mood) or list(pool.values())[0]
    return random.choice(options)


def build_chord_layer(progression_chords, bars: int, genre: str):
    """Build chord layer notes following genre's chord rhythm pattern.
    Uses per-bar variation if available for subtle groove movement.
    Returns notes list and list of chord events with bar/position.
    """
    g = GENRES[genre]
    variations = g.get("chord_variations", [g["chord_pattern"]])
    notes = []
    chord_events = []
    chords_per_pattern = len(progression_chords)

    for bar in range(bars):
        chord = progression_chords[bar % chords_per_pattern]
        chord_events.append({
            "name": chord["name"],
            "degree": chord["degree"],
            "midi_notes": chord["midi_notes"],
            "bar": bar,
        })
        rhythm = variations[bar % len(variations)]
        for offset, dur in rhythm:
            for n in chord["midi_notes"]:
                notes.append({
                    "midi": n,
                    "start": bar * 16 + offset,
                    "duration": dur,
                    "velocity": 75 + (5 if offset == 0 else 0),
                })
    return notes, chord_events


def _stability_factor(complexity: str) -> float:
    """Variation budget per the drum stability spec.
    simple=10%, medium=18%, complex=25%."""
    return {"simple": 0.10, "medium": 0.18, "complex": 0.25}.get(complexity, 0.18)


def _bar_role(bar: int) -> str:
    """Bars 1-2 = stable, bar 3 = light variation, bar 4 = fill.
    Repeats every 4 bars for 8-bar patterns."""
    pos = bar % 4
    if pos < 2:
        return "stable"
    if pos == 2:
        return "variation"
    return "fill"


def _role_scale(role: str) -> float:
    """Multiplier applied to variation amount based on bar role."""
    return {"stable": 0.25, "variation": 0.7, "fill": 1.0}[role]


def _gen_kicks(bar: int, rules: dict, role: str, var_amount: float):
    """Locked kicks always play; zone kicks are added with min-spacing constraint
    and capped by `kick_max_per_bar`. No off-grid jitter — patterns must feel tight."""
    locked = list(rules["kick_locked"])
    zones = list(rules.get("kick_zones", []))
    max_per_bar = rules["kick_max_per_bar"]
    min_spacing = rules["kick_min_spacing"]

    placed = list(locked)

    if zones and role != "stable":
        # How many zone-kicks to add — scales with variation amount + role.
        target_count = int(round(len(zones) * var_amount * _role_scale(role) * 4))
        target_count = min(target_count, max_per_bar - len(placed))
        if target_count > 0:
            shuffled = random.sample(zones, len(zones))
            for z in shuffled:
                if len(placed) - len(locked) >= target_count:
                    break
                if all(abs(z - p) >= min_spacing for p in placed):
                    placed.append(z)

    placed.sort()
    out = []
    for pos in placed:
        is_locked = pos in locked
        out.append({
            "midi": DRUM_KEYS["kick"], "start": bar * 16 + pos, "duration": 1,
            "velocity": random.randint(108, 120) if is_locked else random.randint(88, 102),
            "drum_role": "kick",
        })
    return out


def _gen_snare(bar: int, rules: dict, role: str, var_amount: float):
    """Snare locked to backbeat positions (no double hits). Ghost notes only on
    fill/variation bars, low velocity (<40% of 127), never on locked positions."""
    snare_role = rules.get("snare_role", "snare")
    snare_midi = DRUM_KEYS["clap"] if snare_role == "clap" else DRUM_KEYS["snare"]
    out = []
    for pos in rules["snare_locked"]:
        out.append({
            "midi": snare_midi, "start": bar * 16 + pos, "duration": 1,
            "velocity": random.randint(100, 115), "drum_role": snare_role,
        })

    if role == "stable":
        return out

    pool = [p for p in rules.get("ghost_pool", []) if p not in rules["snare_locked"]]
    max_ghost = rules.get("ghost_max_per_bar", 0)
    if not pool or max_ghost <= 0:
        return out

    target = int(round(len(pool) * var_amount * _role_scale(role) * 3))
    target = min(target, max_ghost)
    if target > 0:
        for g in random.sample(pool, min(target, len(pool))):
            out.append({
                "midi": snare_midi, "start": bar * 16 + g, "duration": 0.5,
                "velocity": random.randint(28, 48),  # <40% of 127
                "drum_role": snare_role,
            })
    return out


def _hat_base_steps(rules: dict):
    """Resolve the locked hi-hat resolution per genre."""
    if rules.get("hat_offbeat_only"):
        return [2, 6, 10, 14]
    base = rules.get("hat_base", "1/8")
    if base == "1/16":
        return list(range(16))
    return list(range(0, 16, 2))


def _gen_hats(bar: int, rules: dict, role: str, var_amount: float):
    """Locked hi-hat base pattern + optional rolls only on fill bars.
    Rolls: max 1-2 per bar, max length 1 beat (4 sixteenths), no overlap."""
    out = []
    for s in _hat_base_steps(rules):
        on_beat = (s % 4 == 0)
        base_vel = 78 if on_beat else 60
        v = max(45, min(105, base_vel + random.randint(-5, 5)))
        out.append({
            "midi": DRUM_KEYS["hat"], "start": bar * 16 + s, "duration": 0.5,
            "velocity": v, "drum_role": "hat",
        })

    if role != "fill":
        return out
    max_rolls = rules.get("hat_roll_max_per_bar", 0)
    zones = list(rules.get("hat_roll_zones", []))
    if max_rolls <= 0 or not zones:
        return out

    # Probability of any roll happening this bar scales with var_amount.
    if random.random() > min(0.85, 0.4 + var_amount * 2):
        return out

    num_rolls = 1 if max_rolls == 1 or var_amount < 0.20 else random.choice([1, 2])
    placed_starts = []
    for _ in range(num_rolls):
        candidates = [z for z in zones if all(abs(z - r) >= 4 for r in placed_starts)]
        if not candidates:
            break
        start_step = random.choice(candidates)
        placed_starts.append(start_step)
        # Roll: 3-4 sub-hits at 1/32 spacing within max 1 beat (4 sixteenths).
        sub_hits = random.choice([3, 4])
        for i in range(sub_hits):
            pos = start_step + i * 0.5
            if pos < 16 and pos < start_step + 4:
                out.append({
                    "midi": DRUM_KEYS["hat"], "start": bar * 16 + pos, "duration": 0.5,
                    "velocity": min(95, 55 + i * 8), "drum_role": "hat",
                })
    return out


def _gen_open_hats(bar: int, rules: dict):
    """Open hats are part of the locked groove (no random placement)."""
    return [{
        "midi": DRUM_KEYS["open_hat"], "start": bar * 16 + p, "duration": 1,
        "velocity": random.randint(60, 80), "drum_role": "open_hat",
    } for p in rules.get("open_hat_locked", [])]


def _gen_perc(bar: int, rules: dict, role: str, var_amount: float):
    """Light percussion fills, scaled by variation amount and role."""
    pool = list(rules.get("perc_pool", []))
    max_per_bar = rules.get("perc_max_per_bar", 0)
    if not pool or max_per_bar <= 0 or role == "stable":
        return []
    target = int(round(len(pool) * var_amount * _role_scale(role) * 2))
    target = min(target, max_per_bar)
    if target <= 0:
        return []
    return [{
        "midi": DRUM_KEYS["perc"], "start": bar * 16 + p, "duration": 0.5,
        "velocity": random.randint(50, 75), "drum_role": "perc",
    } for p in random.sample(pool, min(target, len(pool)))]


def _gen_808(bar: int, chord, role: str):
    """Sub-bass follows chord root. Splits in two only on fill bars."""
    root = chord["midi_notes"][0] % 12
    sub_pitch = 24 + root
    if role == "fill" and random.random() < 0.4:
        return [
            {"midi": sub_pitch, "start": bar * 16, "duration": 9,
             "velocity": 110, "drum_role": "808"},
            {"midi": sub_pitch, "start": bar * 16 + 10, "duration": 6,
             "velocity": 100, "drum_role": "808"},
        ]
    return [{
        "midi": sub_pitch, "start": bar * 16, "duration": 16,
        "velocity": random.randint(105, 118), "drum_role": "808",
    }]


def build_drum_layer(genre: str, bars: int, progression_chords=None, complexity: str = "medium"):
    """Stability-first drum generator.

    Each genre has a FIXED base pattern (locked kicks, locked snare, locked hats).
    Variation is constrained:
      * 10/18/25% variation budget for simple/medium/complex.
      * Bars 1-2 stable, bar 3 light variation, bar 4 fills.
      * Kicks respect min-spacing and per-bar caps.
      * Snare never doubles on locked positions; ghost notes <40% velocity.
      * Hat rolls only on fill bars, max 1-2/bar, max length 1 beat, no overlap.
    """
    rules = GENRE_DRUM_RULES.get(genre, GENRE_DRUM_RULES["pop"])
    base_var = _stability_factor(complexity)

    notes = []
    for bar in range(bars):
        role = _bar_role(bar)
        var_amount = base_var
        notes.extend(_gen_kicks(bar, rules, role, var_amount))
        notes.extend(_gen_snare(bar, rules, role, var_amount))
        notes.extend(_gen_hats(bar, rules, role, var_amount))
        notes.extend(_gen_open_hats(bar, rules))
        notes.extend(_gen_perc(bar, rules, role, var_amount))
        if rules.get("uses_808") and progression_chords:
            chord = progression_chords[bar % len(progression_chords)]
            notes.extend(_gen_808(bar, chord, role))

    notes.sort(key=lambda n: (n["start"], n["midi"]))
    return notes


def build_pad_layer(progression_chords, bars: int):
    """Sustained chords one octave below."""
    notes = []
    chords_per_pattern = len(progression_chords)
    for bar in range(bars):
        chord = progression_chords[bar % chords_per_pattern]
        for n in chord["midi_notes"]:
            notes.append({
                "midi": n - 12,
                "start": bar * 16,
                "duration": 16,
                "velocity": 55,
            })
    return notes


def build_main_melody_rule(progression_chords, bars: int, genre: str, complexity: str, key_root_midi: int, scale_type: str):
    """Rule-based melody walking the scale, hitting chord tones on strong beats."""
    g = GENRES[genre]
    grid = list(g["rhythm_grid"])
    if complexity == "simple":
        grid = grid[::2] or grid[:1]
    elif complexity == "complex":
        # Add a couple of 16th accents
        extra = [p + 1 for p in grid if p + 1 < 16 and (p + 1) not in grid]
        grid = sorted(set(grid + extra[:2]))

    scale_notes = get_scale_notes(key_root_midi, scale_type, octaves=2)
    notes = []
    chords_per_pattern = len(progression_chords)

    for bar in range(bars):
        chord = progression_chords[bar % chords_per_pattern]
        chord_tones = set(n % 12 for n in chord["midi_notes"])
        for i, pos in enumerate(grid):
            # Chord tone on first hit of the bar; otherwise a scale note nearby
            if i == 0:
                pitch = chord["midi_notes"][0] + 12  # one octave above chord root
            else:
                # Pick a scale note in the upper octave
                upper = [n for n in scale_notes if n >= chord["midi_notes"][0] + 7]
                if i % 2 == 0:
                    candidates = [n for n in upper if n % 12 in chord_tones]
                else:
                    candidates = upper
                pitch = random.choice(candidates) if candidates else chord["midi_notes"][0] + 12
            # Duration: until next note or end of bar
            next_pos = grid[i + 1] if i + 1 < len(grid) else 16
            dur = max(1, next_pos - pos)
            notes.append({
                "midi": pitch + 12,  # bump one more octave (main melody on top)
                "start": bar * 16 + pos,
                "duration": dur,
                "velocity": 95,
            })
    return notes


def build_counter_melody_rule(progression_chords, bars: int, key_root_midi: int, scale_type: str):
    """Simple repeating counter pattern, sits an octave below main melody."""
    scale_notes = get_scale_notes(key_root_midi, scale_type, octaves=1)
    pattern_positions = [4, 12]  # off-beats
    notes = []
    chords_per_pattern = len(progression_chords)

    for bar in range(bars):
        chord = progression_chords[bar % chords_per_pattern]
        chord_top = chord["midi_notes"][-1]
        for pos in pattern_positions:
            pitch = chord_top + 12
            # Snap to scale near chord top
            for cand in scale_notes:
                if abs(cand + 12 - pitch) <= 4 and (cand % 12) in {n % 12 for n in chord["midi_notes"]}:
                    pitch = cand + 12
                    break
            notes.append({
                "midi": pitch,
                "start": bar * 16 + pos,
                "duration": 4,
                "velocity": 70,
            })
    return notes


def build_texture_layer(progression_chords, bars: int):
    """Fast 1/16 arp two octaves above."""
    notes = []
    chords_per_pattern = len(progression_chords)
    for bar in range(bars):
        chord = progression_chords[bar % chords_per_pattern]
        arp = chord["midi_notes"] + [chord["midi_notes"][1]]  # 4-note arp
        for i in range(8):  # every 1/8 step
            n = arp[i % len(arp)] + 24
            notes.append({
                "midi": n,
                "start": bar * 16 + i * 2,
                "duration": 2,
                "velocity": 50,
            })
    return notes


def humanize_notes(notes, amount: float = 0.06):
    """Slightly randomize timing and velocity."""
    out = []
    for n in notes:
        out.append({
            **n,
            "start": max(0, n["start"] + random.uniform(-amount, amount)),
            "velocity": max(20, min(127, int(n["velocity"] + random.randint(-8, 8)))),
        })
    return out


def apply_swing(notes, swing: float):
    """Shift off-beat 1/16ths later by `swing` (0..0.5)."""
    if swing <= 0:
        return notes
    out = []
    for n in notes:
        # Determine if this start is on an even or odd 1/16
        pos16 = n["start"] - int(n["start"] // 16) * 16
        if int(round(pos16)) % 2 == 1:
            new_start = n["start"] + swing
            out.append({**n, "start": new_start})
        else:
            out.append(n)
    return out


def find_key_by_name(key_name: str):
    for k in KEYS:
        if k["name"] == key_name:
            return k
    return None


def pick_key_by_mood(mood: str):
    candidates = [k for k in KEYS if mood in k["moods"]]
    if not candidates:
        candidates = KEYS
    return random.choice(candidates)


def random_key():
    return random.choice(KEYS)
