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


def build_drum_layer(genre: str, bars: int, progression_chords=None):
    """Probabilistic genre-aware drum generator.
    - Each call samples random variations within genre rules so output differs every time.
    - Bars 1-2 stay close to the core groove; bar 3 adds subtle variation; bar 4 (and last
      bar of every 4-bar group) adds a fill (extra hits, hat roll, snare ghost).
    - Velocity is jittered per hit; hats can be 1/8, 1/16 or 1/32 (genre-weighted).
    - 808 sub-bass (pitched per chord root) included for trap & hiphop.
    Returns flat list of notes, each tagged with `drum_role`.
    """
    rules = GENRE_DRUM_RULES.get(genre, GENRE_DRUM_RULES["pop"])
    notes = []

    # Decide hat subdivision once per pattern for coherence
    hat_div = random.choices(rules["hat_density_options"], rules["hat_density_weights"])[0]

    for bar in range(bars):
        is_fill_bar = (bar % 4 == 3)
        is_late_bar = (bar % 4 >= 2)

        # ── Kick ──
        kick_steps = list(rules["kick_base"])
        pool = list(rules.get("kick_pool", []))
        # Slightly more kicks on fill bar
        density = rules["kick_density"] + (1 if is_fill_bar and pool else 0)
        if pool and density > 0:
            kick_steps.extend(random.sample(pool, min(density, len(pool))))
        for ks in kick_steps:
            pos = float(ks)
            # Optional off-grid bounce for trap/hiphop
            if rules.get("kick_offgrid_chance", 0) > 0 and ks not in rules["kick_base"]:
                if random.random() < rules["kick_offgrid_chance"]:
                    pos += random.choice([0.25, 0.5, -0.25])
            notes.append({
                "midi": DRUM_KEYS["kick"], "start": bar * 16 + pos, "duration": 1,
                "velocity": random.randint(95, 118), "drum_role": "kick",
            })

        # ── Snare / Clap ──
        snare_role = rules.get("snare_role", "snare")
        snare_midi = DRUM_KEYS["clap"] if snare_role == "clap" else DRUM_KEYS["snare"]
        for sp in rules["snare_positions"]:
            notes.append({
                "midi": snare_midi, "start": bar * 16 + sp, "duration": 1,
                "velocity": random.randint(95, 115), "drum_role": snare_role,
            })
        # Ghost snare hits — honour the genre's snare_role (clap stays clap)
        for gp in rules.get("snare_ghost_pool", []):
            if random.random() < rules.get("ghost_chance", 0):
                notes.append({
                    "midi": snare_midi, "start": bar * 16 + gp, "duration": 0.5,
                    "velocity": random.randint(35, 55), "drum_role": snare_role,
                })
        # Bar 3+/fill bar ghost snare on the "and" of 4
        if is_late_bar and random.random() < 0.35:
            notes.append({
                "midi": snare_midi, "start": bar * 16 + 14.5, "duration": 0.5,
                "velocity": random.randint(50, 70), "drum_role": snare_role,
            })

        # ── Hi-hats ──
        if rules.get("hat_offbeat_only"):
            steps = [2, 6, 10, 14]
        elif hat_div == 8:
            steps = list(range(0, 16, 2))
        elif hat_div == 16:
            steps = list(range(0, 16))
        else:  # 32
            steps = [s / 2 for s in range(0, 32)]
        jitter = rules.get("hat_velocity_jitter", 10)
        for s in steps:
            on_beat = (float(s) % 4 == 0)
            base_vel = 75 if on_beat else 58
            v = max(40, min(110, base_vel + random.randint(-jitter, jitter)))
            notes.append({
                "midi": DRUM_KEYS["hat"], "start": bar * 16 + s, "duration": 0.5,
                "velocity": v, "drum_role": "hat",
            })
        # Hat roll fill on bar 4 (last 1/4 of bar)
        if is_fill_bar and not rules.get("hat_offbeat_only"):
            roll_start = random.choice([12, 13, 14])
            for r in (0, 0.5, 1, 1.5, 2):
                pos = roll_start + r
                if pos < 16:
                    notes.append({
                        "midi": DRUM_KEYS["hat"], "start": bar * 16 + pos, "duration": 0.5,
                        "velocity": 50 + int(r * 10), "drum_role": "hat",
                    })

        # ── Open hat ──
        for op in rules.get("open_hat_positions", []):
            notes.append({
                "midi": DRUM_KEYS["open_hat"], "start": bar * 16 + op, "duration": 1,
                "velocity": random.randint(60, 80), "drum_role": "open_hat",
            })

        # ── Perc (probabilistic, more frequent on fill bar) ──
        perc_chance = rules.get("perc_chance", 0)
        if is_fill_bar:
            perc_chance = min(0.85, perc_chance + 0.3)
        if perc_chance > 0 and rules.get("perc_pool"):
            num_perc = 1 if not is_fill_bar else random.choice([1, 2])
            for _ in range(num_perc):
                if random.random() < perc_chance:
                    pp = random.choice(rules["perc_pool"])
                    notes.append({
                        "midi": DRUM_KEYS["perc"], "start": bar * 16 + pp, "duration": 0.5,
                        "velocity": random.randint(50, 75), "drum_role": "perc",
                    })

        # ── 808 sub-bass (genre-conditional, follows chord root) ──
        if rules.get("uses_808") and progression_chords:
            chord = progression_chords[bar % len(progression_chords)]
            root = chord["midi_notes"][0] % 12
            sub_pitch = 24 + root
            if is_fill_bar and random.random() < 0.5:
                # Two-hit slide pattern on fill bar
                notes.append({
                    "midi": sub_pitch, "start": bar * 16, "duration": 9,
                    "velocity": 110, "drum_role": "808",
                })
                notes.append({
                    "midi": sub_pitch, "start": bar * 16 + 10, "duration": 6,
                    "velocity": 100, "drum_role": "808",
                })
            else:
                notes.append({
                    "midi": sub_pitch, "start": bar * 16, "duration": 16,
                    "velocity": random.randint(105, 118), "drum_role": "808",
                })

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
