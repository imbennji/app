"""Music theory constants and genre/mood mappings."""

# Note name -> semitone offset from C
NOTE_TO_SEMITONE = {
    "C": 0, "C#": 1, "Db": 1, "D": 2, "D#": 3, "Eb": 3,
    "E": 4, "F": 5, "F#": 6, "Gb": 6, "G": 7, "G#": 8,
    "Ab": 8, "A": 9, "A#": 10, "Bb": 10, "B": 11,
}

SEMITONE_TO_NOTE = ["C", "C#", "D", "D#", "E", "F", "F#", "G", "G#", "A", "A#", "B"]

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
    {"name": "D minor", "root": "D", "scale": "minor", "emotion": "sad, dramatic", "moods": ["sad", "dark"]},
    {"name": "A minor", "root": "A", "scale": "minor", "emotion": "neutral sad, melodic", "moods": ["sad", "ambient"]},
    {"name": "C# minor", "root": "C#", "scale": "minor", "emotion": "emotional, modern, ambient", "moods": ["ambient", "sad", "dark"]},
    {"name": "G minor", "root": "G", "scale": "minor", "emotion": "dark, aggressive", "moods": ["dark", "aggressive"]},
    {"name": "E minor", "root": "E", "scale": "minor", "emotion": "nostalgic, emotional", "moods": ["sad", "ambient"]},
    {"name": "B minor", "root": "B", "scale": "minor", "emotion": "deep, moody", "moods": ["dark", "sad"]},
    {"name": "C major", "root": "C", "scale": "major", "emotion": "happy, simple, clean", "moods": ["happy"]},
    {"name": "G major", "root": "G", "scale": "major", "emotion": "bright, uplifting", "moods": ["happy"]},
    {"name": "D major", "root": "D", "scale": "major", "emotion": "energetic, positive", "moods": ["happy", "aggressive"]},
    {"name": "A major", "root": "A", "scale": "major", "emotion": "emotional but hopeful", "moods": ["happy", "ambient"]},
    {"name": "F major", "root": "F", "scale": "major", "emotion": "warm, soft", "moods": ["ambient", "happy"]},
    {"name": "E major", "root": "E", "scale": "major", "emotion": "bright, modern", "moods": ["happy"]},
]

# Genre BPM ranges and groove rules.
# `chord_variations` is a list of (offset, duration) lists (one per bar slot).
# The bar index modulo len(variations) selects the rhythm pattern, giving subtle
# per-chord variation across the loop.
GENRES = {
    "trap": {
        "bpm_range": [130, 170],
        "default_bpm": 140,
        "description": "sparse, emotional, melodic",
        "chord_pattern": [(0, 16)],
        "chord_variations": [
            [(0, 16)],                      # bar 1: one long sustain
            [(0, 16)],                      # bar 2: same
            [(0, 12), (12, 4)],             # bar 3: hit + late stab
            [(0, 6), (6, 2), (10, 6)],      # bar 4: stutter for tension before loop
        ],
        "melody_density": "sparse",
        "swing_default": 0.0,
        "rhythm_grid": [0, 6, 8, 10, 14],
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

# Drum patterns per genre. GM drum keys: 36 kick, 38 snare, 39 clap, 42 closed-hat,
# 46 open-hat, 49 crash. Each entry is list of (step_in_16ths, velocity).
DRUM_PATTERNS = {
    "trap": {
        "kick":      [(0, 110), (6, 95), (10, 100)],
        "snare":     [(4, 105), (12, 105)],
        "hat":       [(0, 70), (2, 60), (4, 70), (6, 60), (7, 50), (8, 70),
                      (10, 60), (11, 50), (11.5, 50), (12, 70), (14, 60)],
        "open_hat":  [(14, 65)],
    },
    "pop": {
        "kick":      [(0, 110), (8, 110)],
        "snare":     [(4, 100), (12, 100)],
        "hat":       [(0, 70), (2, 60), (4, 70), (6, 60),
                      (8, 70), (10, 60), (12, 70), (14, 60)],
        "open_hat":  [(14, 65)],
    },
    "house": {
        "kick":      [(0, 110), (4, 110), (8, 110), (12, 110)],
        "clap":      [(4, 100), (12, 100)],
        "hat":       [(2, 70), (6, 70), (10, 70), (14, 70)],
        "open_hat":  [(2, 60), (10, 60)],
    },
    "techno": {
        "kick":      [(0, 115), (4, 115), (8, 115), (12, 115)],
        "snare":     [(4, 70), (12, 70)],
        "hat":       [(0, 60), (2, 70), (4, 60), (6, 70),
                      (8, 60), (10, 70), (12, 60), (14, 70)],
        "open_hat":  [(14, 75)],
    },
}

DRUM_KEYS = {
    "kick": 36,
    "snare": 38,
    "clap": 39,
    "hat": 42,        # closed hat
    "open_hat": 46,
    "crash": 49,
}

# Mood -> chord progression (Roman numerals, 4 chords)
PROGRESSIONS_MAJOR = {
    "happy": [["I", "V", "vi", "IV"], ["I", "IV", "V", "I"]],
    "ambient": [["I", "iii", "vi", "IV"], ["I", "vi", "IV", "V"]],
    "sad": [["vi", "IV", "I", "V"], ["IV", "I", "V", "vi"]],
    "dark": [["vi", "IV", "ii", "V"], ["iii", "vi", "IV", "I"]],
    "aggressive": [["I", "V", "IV", "V"], ["I", "vi", "IV", "V"]],
}
PROGRESSIONS_MINOR = {
    "sad": [["i", "VI", "III", "VII"], ["i", "iv", "VI", "V"]],
    "dark": [["i", "iv", "VII", "III"], ["i", "VI", "iv", "V"]],
    "ambient": [["i", "III", "VI", "iv"], ["i", "VII", "VI", "VII"]],
    "happy": [["i", "VII", "VI", "VII"], ["III", "VII", "i", "VI"]],
    "aggressive": [["i", "VII", "VI", "V"], ["i", "iv", "v", "i"]],
}

MOODS = ["sad", "dark", "happy", "ambient", "aggressive"]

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
