export const LAYER_COLORS = {
  chords:         "#3B82F6",
  main_melody:    "#00E5FF",
  counter_melody: "#A855F7",
  pad:            "#F97316",
  texture:        "#EAB308",
  drums:          "#EF4444",
};

export const LAYER_LABELS = {
  chords:         "Chords",
  main_melody:    "Main Melody",
  counter_melody: "Counter",
  pad:            "Pad",
  texture:        "Texture",
  drums:          "Drums",
};

export const LAYER_ORDER = ["main_melody", "counter_melody", "chords", "pad", "texture", "drums"];

const NOTE_NAMES = ["C","C#","D","D#","E","F","F#","G","G#","A","A#","B"];
const NOTE_NAMES_FLAT = ["C","Db","D","Eb","E","F","Gb","G","Ab","A","Bb","B"];

export function midiToName(m, useFlats = false) {
  const arr = useFlats ? NOTE_NAMES_FLAT : NOTE_NAMES;
  const n = arr[m % 12];
  const o = Math.floor(m / 12) - 1;
  return `${n}${o}`;
}

// Returns true if a key uses flats in its proper notation (F major, D minor, G minor).
export function keyUsesFlats(pattern) {
  if (!pattern || !pattern.key) return false;
  const k = pattern.key;
  return k === "F major" || k === "D minor" || k === "G minor";
}
