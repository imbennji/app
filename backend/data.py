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
    "maj": [0, 4, 7],
    "min": [0, 3, 7],
    "dim": [0, 3, 6],
    "maj7": [0, 4, 7, 11],
    "min7": [0, 3, 7, 10],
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

# Genre BPM ranges and groove rules
GENRES = {
    "trap": {
        "bpm_range": [130, 170],
        "default_bpm": 140,
        "description": "sparse, emotional, melodic",
        "chord_pattern": [(0, 16)],  # one chord per bar, sustained
        "melody_density": "sparse",
        "swing_default": 0.0,
        "rhythm_grid": [0, 6, 8, 10, 14],  # 16th positions
    },
    "pop": {
        "bpm_range": [90, 130],
        "default_bpm": 110,
        "description": "catchy, simple, rhythmic",
        "chord_pattern": [(0, 8), (8, 8)],  # half notes
        "melody_density": "medium",
        "swing_default": 0.0,
        "rhythm_grid": [0, 2, 4, 6, 8, 10, 12, 14],
    },
    "house": {
        "bpm_range": [120, 130],
        "default_bpm": 124,
        "description": "repetitive, groove-based, chord-driven",
        "chord_pattern": [(2, 2), (6, 2), (10, 2), (14, 2)],  # off-beat stabs
        "melody_density": "medium",
        "swing_default": 0.08,
        "rhythm_grid": [0, 4, 6, 8, 12, 14],
    },
    "techno": {
        "bpm_range": [120, 150],
        "default_bpm": 128,
        "description": "minimal, hypnotic, pattern-focused",
        "chord_pattern": [(0, 4), (4, 4), (8, 4), (12, 4)],  # 1/4 stabs
        "melody_density": "minimal",
        "swing_default": 0.0,
        "rhythm_grid": [0, 4, 8, 12],
    },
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
}
