"""Music theory constants and genre/mood mappings."""

# Note name -> semitone offset from C
NOTE_TO_SEMITONE = {
    "C": 0, "C#": 1, "Db": 1, "D": 2, "D#": 3, "Eb": 3,
    "E": 4, "F": 5, "F#": 6, "Gb": 6, "G": 7, "G#": 8,
    "Ab": 8, "A": 9, "A#": 10, "Bb": 10, "B": 11,
}

SEMITONE_TO_NOTE = ["C", "C#", "D", "D#", "E", "F", "F#", "G", "G#", "A", "A#", "B"]
SEMITONE_TO_NOTE_FLAT = ["C", "Db", "D", "Eb", "E", "F", "Gb", "G", "Ab", "A", "Bb", "B"]

# Keys whose tonic uses a flat for proper notation; their chord names should
# spell accidentals as flats (Bb, Eb) instead of sharps (A#, D#).
FLAT_KEY_ROOTS = {"F", "D", "G"}  # F major, D minor, G minor (F major→Bb; D minor→Bb; G minor→Bb,Eb)

# Scale intervals from root
SCALE_INTERVALS = {
    "major": [0, 2, 4, 5, 7, 9, 11],
    "minor": [0, 2, 3, 5, 7, 8, 10],  # natural minor
}

# Chord qualities for each scale degree
DEGREE_QUALITY = {
    "major": ["maj", "min", "min", "maj", "maj", "min", "dim"],
    "minor": ["min", "dim", "maj", "min", "min", "maj", "maj"],
}

# Triad intervals
CHORD_INTERVALS = {
    "maj":  [0, 4, 7],
    "min":  [0, 3, 7],
    "dim":  [0, 3, 6],
    "maj7": [0, 4, 7, 11],
    "min7": [0, 3, 7, 10],
    "dom7": [0, 4, 7, 10],
    "m7b5": [0, 3, 6, 10],
}

# When extended_harmony=True, upgrade triads to 7th chords by quality
SEVENTH_FOR = {
    "maj": "maj7",
    "min": "min7",
    "dim": "m7b5",
}

# Roman numeral -> 0-indexed scale degree
ROMAN_TO_DEGREE = {
    "I": 0, "II": 1, "III": 2, "IV": 3, "V": 4, "VI": 5, "VII": 6,
    "i": 0, "ii": 1, "iii": 2, "iv": 3, "v": 4, "vi": 5, "vii": 6,
}

# All keys with emotional descriptions
KEYS = [
    {"name": "F# minor", "root": "F#", "scale": "minor", "emotion": "dark, emotional, introspective", "moods": ["dark", "sad", "ambient"]},
    {"name": "D minor",  "root": "D",  "scale": "minor", "emotion": "sad, dramatic",                 "moods": ["sad", "dark", "love"]},
    {"name": "A minor",  "root": "A",  "scale": "minor", "emotion": "neutral sad, melodic",          "moods": ["sad", "ambient", "love"]},
    {"name": "C# minor", "root": "C#", "scale": "minor", "emotion": "emotional, modern, ambient",    "moods": ["ambient", "sad", "dark", "love"]},
    {"name": "G minor",  "root": "G",  "scale": "minor", "emotion": "dark, aggressive",              "moods": ["dark", "aggressive"]},
    {"name": "E minor",  "root": "E",  "scale": "minor", "emotion": "nostalgic, emotional",          "moods": ["sad", "ambient", "love"]},
    {"name": "B minor",  "root": "B",  "scale": "minor", "emotion": "deep, moody",                   "moods": ["dark", "sad"]},
    {"name": "C major",  "root": "C",  "scale": "major", "emotion": "happy, simple, clean",          "moods": ["happy"]},
    {"name": "G major",  "root": "G",  "scale": "major", "emotion": "bright, uplifting",             "moods": ["happy"]},
    {"name": "D major",  "root": "D",  "scale": "major", "emotion": "energetic, positive",           "moods": ["happy", "aggressive"]},
    {"name": "A major",  "root": "A",  "scale": "major", "emotion": "emotional but hopeful",         "moods": ["happy", "ambient", "love"]},
    {"name": "F major",  "root": "F",  "scale": "major", "emotion": "warm, soft, romantic",          "moods": ["ambient", "happy", "love"]},
    {"name": "E major",  "root": "E",  "scale": "major", "emotion": "bright, modern",                "moods": ["happy", "love"]},
]

# Genre BPM ranges and groove rules.
# `chord_variations` is a list of (offset, duration) lists (one per bar slot).
# The bar index modulo len(variations) selects the rhythm pattern, giving subtle
# per-chord variation across the loop.
GENRES = {
    "hiphop": {
        "bpm_range": [70, 100],
        "default_bpm": 88,
        "description": "raw, head-nodding, vocal-driven",
        "chord_pattern": [(0, 16)],
        "chord_variations": [
            [(0, 16)],
            [(0, 16)],
            [(0, 14), (14, 2)],
            [(0, 8), (8, 4), (12, 4)],
        ],
        "melody_density": "sparse",
        "swing_default": 0.0,
        "rhythm_grid": [0, 4, 6, 10],
        "uses_808": True,
    },
    "trap": {
        "bpm_range": [130, 170],
        "default_bpm": 140,
        "description": "sparse, emotional, melodic",
        "chord_pattern": [(0, 16)],
        "chord_variations": [
            [(0, 16)],
            [(0, 16)],
            [(0, 12), (12, 4)],
            [(0, 6), (6, 2), (10, 6)],
        ],
        "melody_density": "sparse",
        "swing_default": 0.0,
        "rhythm_grid": [0, 6, 8, 10, 14],
        "uses_808": True,
    },
    "pop": {
        "bpm_range": [90, 130],
        "default_bpm": 110,
        "description": "catchy, simple, rhythmic",
        "chord_pattern": [(0, 8), (8, 8)],
        "chord_variations": [
            [(0, 8), (8, 8)],
            [(0, 8), (8, 8)],
            [(0, 8), (8, 8)],
            [(0, 8), (8, 4), (12, 4)],      # extra hit on bar 4 for lift
        ],
        "melody_density": "medium",
        "swing_default": 0.0,
        "rhythm_grid": [0, 2, 4, 6, 8, 10, 12, 14],
    },
    "house": {
        "bpm_range": [120, 130],
        "default_bpm": 124,
        "description": "repetitive, groove-based, chord-driven",
        "chord_pattern": [(2, 2), (6, 2), (10, 2), (14, 2)],
        "chord_variations": [
            [(2, 2), (6, 2), (10, 2), (14, 2)],
            [(2, 2), (6, 2), (10, 2), (14, 2)],
            [(2, 2), (6, 2), (10, 2), (14, 2)],
            [(2, 2), (6, 2), (10, 4), (14, 2)],  # slightly longer 3rd stab on bar 4
        ],
        "melody_density": "medium",
        "swing_default": 0.08,
        "rhythm_grid": [0, 4, 6, 8, 12, 14],
    },
    "techno": {
        "bpm_range": [120, 150],
        "default_bpm": 128,
        "description": "minimal, hypnotic, pattern-focused",
        "chord_pattern": [(0, 4), (4, 4), (8, 4), (12, 4)],
        "chord_variations": [
            [(0, 4), (4, 4), (8, 4), (12, 4)],
            [(0, 4), (4, 4), (8, 4), (12, 4)],
            [(0, 4), (4, 4), (8, 4), (12, 4)],
            [(0, 4), (4, 4), (8, 4), (12, 2), (14, 2)],  # 16th split on last beat
        ],
        "melody_density": "minimal",
        "swing_default": 0.0,
        "rhythm_grid": [0, 4, 8, 12],
    },
}

# Drum patterns per genre. GM drum keys: 36 kick, 38 snare, 39 clap,
# 37 side-stick (rim), 42 closed-hat, 44 pedal-hat, 46 open-hat,
# 49 crash, 56 cowbell. Each entry is list of (step, velocity) at 1/16 grid;
# fractional steps create hi-hat rolls (e.g. 7.5 = mid-step 1/32).
DRUM_PATTERNS = {
    "hiphop": {
        "kick":     [(0, 115), (7, 95), (10, 105)],
        "snare":    [(4, 105), (12, 105)],
        "hat":      [(0, 75), (2, 60), (4, 75), (6, 60), (7, 55), (7.5, 50),
                     (8, 75), (10, 60), (11, 55), (11.5, 50), (12, 75),
                     (14, 60), (15, 55), (15.5, 50)],
        "open_hat": [(14, 70)],
        "perc":     [(3, 55), (11, 55)],
    },
    "trap": {
        "kick":      [(0, 115), (6, 90), (10, 105), (14, 80)],
        "clap":      [(4, 110), (12, 110)],
        "hat":       [(0, 80), (2, 65), (4, 80), (6, 65), (7, 60), (7.5, 55),
                      (8, 80), (10, 65), (11, 60), (11.5, 55), (11.75, 50),
                      (12, 80), (14, 65), (15, 60), (15.5, 55)],
        "open_hat":  [(14, 70)],
        "perc":      [(3, 60), (11, 55)],
    },
    "pop": {
        "kick":      [(0, 110), (8, 110)],
        "snare":     [(4, 100), (12, 100)],
        "hat":       [(0, 75), (2, 65), (4, 75), (6, 65),
                      (8, 75), (10, 65), (12, 75), (14, 65)],
        "open_hat":  [(14, 70)],
        "perc":      [(2, 50), (6, 50), (10, 50), (14, 50)],
    },
    "house": {
        "kick":      [(0, 115), (4, 115), (8, 115), (12, 115)],
        "clap":      [(4, 105), (12, 105)],
        "hat":       [(2, 75), (6, 75), (10, 75), (14, 75)],
        "open_hat":  [(2, 65), (10, 65)],
        "perc":      [(11, 55), (15, 50)],
    },
    "techno": {
        "kick":      [(0, 118), (4, 118), (8, 118), (12, 118)],
        "snare":     [(4, 60), (12, 60)],
        "hat":       [(0, 65), (2, 75), (4, 65), (6, 75),
                      (8, 65), (10, 75), (12, 65), (14, 75)],
        "open_hat":  [(14, 80)],
        "perc":      [(3, 55), (7, 55), (11, 55), (15, 55)],
    },
}

DRUM_KEYS = {
    "kick":     36,  # Bass Drum 1
    "snare":    38,  # Acoustic Snare
    "clap":     39,  # Hand Clap
    "rim":      37,  # Side Stick
    "hat":      42,  # Closed Hi-Hat
    "open_hat": 46,  # Open Hi-Hat
    "perc":     56,  # Cowbell (used as generic perc)
    "crash":    49,
}

# Genre-specific 808 sub-bass rhythm patterns (positions in 16ths within a bar).
# Each tuple: (step, sustain_in_16ths). Pitch is set elsewhere from chord root.
# Genre-aware probabilistic drum rules. Each generation samples from these
# pools so patterns differ each time but stay genre-correct.
GENRE_DRUM_RULES = {
    "trap": {
        "kick_base": [0],
        "kick_pool": [6, 7, 10, 11, 12, 14],
        "kick_density": 2,
        "kick_offgrid_chance": 0.45,        # shift kick by .25/.5 for off-grid bounce
        "snare_positions": [4, 12],
        "snare_role": "snare",
        "snare_ghost_pool": [11, 15],
        "ghost_chance": 0.12,
        "hat_density_options": [16, 32],
        "hat_density_weights": [0.55, 0.45],
        "hat_velocity_jitter": 18,
        "open_hat_positions": [14],
        "perc_chance": 0.35,
        "perc_pool": [3, 7, 11, 15],
        "uses_808": True,
        "hat_offbeat_only": False,
    },
    "hiphop": {
        "kick_base": [0],
        "kick_pool": [7, 10, 11, 12],
        "kick_density": 2,
        "kick_offgrid_chance": 0.25,
        "snare_positions": [4, 12],
        "snare_role": "snare",
        "snare_ghost_pool": [7, 11, 15],
        "ghost_chance": 0.22,
        "hat_density_options": [8, 16],
        "hat_density_weights": [0.45, 0.55],
        "hat_velocity_jitter": 14,
        "open_hat_positions": [14],
        "perc_chance": 0.4,
        "perc_pool": [3, 7, 11, 15],
        "uses_808": True,
        "hat_offbeat_only": False,
    },
    "pop": {
        "kick_base": [0, 8],
        "kick_pool": [6, 10, 12, 14],
        "kick_density": 1,
        "kick_offgrid_chance": 0.0,
        "snare_positions": [4, 12],
        "snare_role": "snare",
        "snare_ghost_pool": [],
        "ghost_chance": 0,
        "hat_density_options": [8],
        "hat_density_weights": [1.0],
        "hat_velocity_jitter": 8,
        "open_hat_positions": [14],
        "perc_chance": 0.4,
        "perc_pool": [2, 6, 10, 14],
        "uses_808": False,
        "hat_offbeat_only": False,
    },
    "house": {
        "kick_base": [0, 4, 8, 12],
        "kick_pool": [],
        "kick_density": 0,
        "kick_offgrid_chance": 0.0,
        "snare_positions": [4, 12],
        "snare_role": "clap",
        "snare_ghost_pool": [],
        "ghost_chance": 0,
        "hat_density_options": [16],
        "hat_density_weights": [1.0],
        "hat_velocity_jitter": 6,
        "open_hat_positions": [2, 6, 10, 14],
        "perc_chance": 0.55,
        "perc_pool": [3, 11, 15],
        "uses_808": False,
        "hat_offbeat_only": True,           # hats only on off-beats (2,6,10,14)
    },
    "techno": {
        "kick_base": [0, 4, 8, 12],
        "kick_pool": [],
        "kick_density": 0,
        "kick_offgrid_chance": 0.0,
        "snare_positions": [4, 12],
        "snare_role": "snare",
        "snare_ghost_pool": [],
        "ghost_chance": 0,
        "hat_density_options": [16, 32],
        "hat_density_weights": [0.7, 0.3],
        "hat_velocity_jitter": 10,
        "open_hat_positions": [14],
        "perc_chance": 0.6,
        "perc_pool": [3, 7, 11, 15],
        "uses_808": False,
        "hat_offbeat_only": False,
    },
}

# Per-genre, per-element drum sound suggestions (matches the user's spec).
DRUM_SOUND_DESIGN = {
    "trap": {
        "kick":     {"type": "punchy 808 kick",            "tone": "distorted, long tail",  "role": "main thump"},
        "snare":    {"type": "bright clap + snare layer",  "tone": "snappy, wide",          "role": "backbeat"},
        "hat":      {"type": "tight crisp digital hats",   "tone": "shimmery",              "role": "groove driver + rolls"},
        "open_hat": {"type": "short sharp open hat",       "tone": "metallic",              "role": "groove accent"},
        "perc":     {"type": "rimshots + clicks + FX",     "tone": "metallic, glitchy",     "role": "fills, accents"},
        "808":      {"type": "deep sub 808",               "tone": "saturated, long",       "role": "low-end melody"},
    },
    "hiphop": {
        "kick":     {"type": "warm punchy kick",           "tone": "round, woody",          "role": "head-nod thump"},
        "snare":    {"type": "dusty textured snare",       "tone": "vintage, crunchy",      "role": "backbeat (2 & 4)"},
        "hat":      {"type": "loose slightly swung hats",  "tone": "lo-fi, breathy",        "role": "groove driver"},
        "open_hat": {"type": "warm open hat",              "tone": "splashy, soft",         "role": "groove accent"},
        "perc":     {"type": "rimshots + vinyl textures",  "tone": "warm, characterful",    "role": "fills"},
        "808":      {"type": "warm sub 808",               "tone": "round, sustained",      "role": "low-end melody"},
    },
    "pop": {
        "kick":     {"type": "clean punchy kick",          "tone": "tight, modern",         "role": "downbeat anchor"},
        "snare":    {"type": "bright wide snare/clap",     "tone": "polished, snappy",      "role": "backbeat"},
        "hat":      {"type": "soft clean hats",            "tone": "polished",              "role": "1/8 groove"},
        "open_hat": {"type": "soft open hat",              "tone": "airy",                  "role": "lift before downbeat"},
        "perc":     {"type": "snaps + light percussion",   "tone": "crisp",                 "role": "ear candy"},
    },
    "house": {
        "kick":     {"type": "deep round kick",            "tone": "warm, sub-heavy",       "role": "4-on-the-floor"},
        "snare":    {"type": "short snappy clap",          "tone": "tight, layered",        "role": "backbeat (clap)"},
        "hat":      {"type": "crisp closed hat",           "tone": "bright, clean",         "role": "off-beat groove"},
        "open_hat": {"type": "airy wide open hat",         "tone": "splashy",               "role": "between kicks"},
        "perc":     {"type": "shakers + loop hits",        "tone": "rhythmic, organic",     "role": "movement"},
    },
    "techno": {
        "kick":     {"type": "deep heavy kick",            "tone": "slightly distorted",    "role": "driving 4-on-floor"},
        "snare":    {"type": "minimal noise snare",        "tone": "industrial",            "role": "tension layer"},
        "hat":      {"type": "metallic repetitive hats",   "tone": "harsh, hypnotic",       "role": "1/16 hypnotic"},
        "open_hat": {"type": "metallic open hat",          "tone": "industrial sustain",    "role": "syncopated accent"},
        "perc":     {"type": "industrial textures",        "tone": "loop-based",            "role": "atmospheric layer"},
    },
}

# Instrument options — restricted to piano and guitar families only.
# `melody_preset` drives the main-melody synth: piano family -> bell, guitar family -> pluck.
INSTRUMENTS = {
    "piano":           {"label": "Acoustic Piano",  "family": "piano", "gm": 0,  "tone_preset": "piano",          "melody_preset": "bell"},
    "electric_piano":  {"label": "Electric Piano",  "family": "piano", "gm": 4,  "tone_preset": "electric_piano", "melody_preset": "bell"},
    "rhodes":          {"label": "Rhodes",          "family": "piano", "gm": 4,  "tone_preset": "rhodes",         "melody_preset": "bell"},
    "guitar_acoustic": {"label": "Acoustic Guitar", "family": "guitar","gm": 25, "tone_preset": "guitar_acoustic","melody_preset": "pluck"},
    "guitar_clean":    {"label": "Clean Guitar",    "family": "guitar","gm": 27, "tone_preset": "guitar_clean",   "melody_preset": "pluck"},
}

# Recommended instruments per genre (in display order). First entry is the default.
GENRE_INSTRUMENTS = {
    "hiphop": ["rhodes", "piano", "electric_piano", "guitar_acoustic"],
    "trap":   ["rhodes", "electric_piano", "piano", "guitar_clean"],
    "pop":    ["piano", "electric_piano", "guitar_clean", "guitar_acoustic"],
    "house":  ["rhodes", "electric_piano", "piano"],
    "techno": ["electric_piano", "rhodes", "piano"],
}

# Mood -> chord progression (Roman numerals, 4 chords)
PROGRESSIONS_MAJOR = {
    "happy":      [["I", "V", "vi", "IV"], ["I", "IV", "V", "I"]],
    "love":       [["I", "vi", "IV", "V"], ["IV", "V", "iii", "vi"], ["I", "V", "vi", "iii"]],
    "ambient":    [["I", "iii", "vi", "IV"], ["I", "vi", "IV", "V"]],
    "sad":        [["vi", "IV", "I", "V"], ["IV", "I", "V", "vi"]],
    "dark":       [["vi", "IV", "ii", "V"], ["iii", "vi", "IV", "I"]],
    "aggressive": [["I", "V", "IV", "V"], ["I", "vi", "IV", "V"]],
}
PROGRESSIONS_MINOR = {
    "sad":        [["i", "VI", "III", "VII"], ["i", "iv", "VI", "V"]],
    "dark":       [["i", "iv", "VII", "III"], ["i", "VI", "iv", "V"]],
    "love":       [["i", "VI", "iv", "V"], ["i", "iv", "VII", "III"], ["VI", "III", "i", "iv"]],
    "ambient":    [["i", "III", "VI", "iv"], ["i", "VII", "VI", "VII"]],
    "happy":      [["i", "VII", "VI", "VII"], ["III", "VII", "i", "VI"]],
    "aggressive": [["i", "VII", "VI", "V"], ["i", "iv", "v", "i"]],
}

MOODS = ["sad", "dark", "happy", "love", "ambient", "aggressive"]

COMPLEXITIES = ["simple", "medium", "complex"]

CREATIVITY_MODES = ["strict", "balanced", "creative"]

# Sound design defaults (rule-based fallback)
SOUND_DEFAULTS = {
    "chords": {
        "type": "soft electric piano",
        "tone": "warm, slightly muted",
        "texture": "soft, polished",
        "role": "harmonic foundation, sits low-mid",
    },
    "main_melody": {
        "type": "bell pluck lead",
        "tone": "bright, crystalline",
        "texture": "sharp attack, clean tail",
        "role": "primary emotional focus, sits on top",
    },
    "counter_melody": {
        "type": "soft mallet",
        "tone": "dampened, intimate",
        "texture": "rounded, percussive",
        "role": "answering phrase, fills gaps in main melody",
    },
    "pad": {
        "type": "analog warm pad",
        "tone": "lush, slow attack",
        "texture": "airy, sustained",
        "role": "background atmosphere, glues mix together",
    },
    "texture": {
        "type": "shimmer arp",
        "tone": "high, sparkly",
        "texture": "fast, granular",
        "role": "movement and detail, very subtle in mix",
    },
    "drums": {
        "type": "punchy genre kit",
        "tone": "tight, punchy",
        "texture": "percussive, sharp transients",
        "role": "rhythmic foundation, drives the groove",
    },
}
