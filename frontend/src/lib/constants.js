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
export function midiToName(m) {
  const n = NOTE_NAMES[m % 12];
  const o = Math.floor(m / 12) - 1;
  return `${n}${o}`;
}
