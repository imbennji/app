import * as Tone from "tone";

let synths = null;
let scheduledIds = [];

const LAYER_PRESETS = {
  chords: () => new Tone.PolySynth(Tone.Synth, {
    oscillator: { type: "fmsine", modulationType: "triangle" },
    envelope: { attack: 0.04, decay: 0.3, sustain: 0.6, release: 0.8 },
  }).toDestination(),
  main_melody: () => new Tone.PolySynth(Tone.Synth, {
    oscillator: { type: "triangle" },
    envelope: { attack: 0.005, decay: 0.15, sustain: 0.3, release: 0.4 },
  }).toDestination(),
  counter_melody: () => new Tone.PolySynth(Tone.Synth, {
    oscillator: { type: "sine" },
    envelope: { attack: 0.002, decay: 0.12, sustain: 0.2, release: 0.5 },
  }).toDestination(),
  pad: () => new Tone.PolySynth(Tone.Synth, {
    oscillator: { type: "sawtooth" },
    envelope: { attack: 0.6, decay: 0.4, sustain: 0.7, release: 1.5 },
  }).toDestination(),
  texture: () => new Tone.PolySynth(Tone.Synth, {
    oscillator: { type: "square" },
    envelope: { attack: 0.001, decay: 0.05, sustain: 0.0, release: 0.1 },
  }).toDestination(),
};

const LAYER_VOLUMES = {
  chords: -10,
  main_melody: -6,
  counter_melody: -14,
  pad: -18,
  texture: -22,
  drums: -8,
};

// Drum kit: lightweight Tone synths mapped from GM keys
function buildDrumKit() {
  const kick = new Tone.MembraneSynth({
    pitchDecay: 0.05,
    octaves: 6,
    envelope: { attack: 0.001, decay: 0.4, sustain: 0.0, release: 0.3 },
  }).toDestination();
  const snare = new Tone.NoiseSynth({
    noise: { type: "white" },
    envelope: { attack: 0.001, decay: 0.18, sustain: 0.0, release: 0.05 },
  }).toDestination();
  const clap = new Tone.NoiseSynth({
    noise: { type: "pink" },
    envelope: { attack: 0.002, decay: 0.14, sustain: 0.0, release: 0.04 },
  }).toDestination();
  const hat = new Tone.MetalSynth({
    frequency: 250,
    envelope: { attack: 0.001, decay: 0.05, release: 0.01 },
    harmonicity: 5.1,
    modulationIndex: 32,
    resonance: 4000,
    octaves: 1.5,
  }).toDestination();
  hat.volume.value = -22;
  const openHat = new Tone.MetalSynth({
    frequency: 250,
    envelope: { attack: 0.001, decay: 0.25, release: 0.1 },
    harmonicity: 5.1,
    modulationIndex: 32,
    resonance: 4000,
    octaves: 1.5,
  }).toDestination();
  openHat.volume.value = -24;

  return {
    triggerByMidi(midi, time, vel = 100) {
      const v = vel / 127;
      switch (midi) {
        case 36: kick.triggerAttackRelease("C2", "8n", time, v); break;
        case 38: snare.triggerAttackRelease("16n", time, v); break;
        case 39: clap.triggerAttackRelease("16n", time, v); break;
        case 42: hat.triggerAttackRelease("32n", time, v * 0.8); break;
        case 46: openHat.triggerAttackRelease("8n", time, v * 0.7); break;
        default: snare.triggerAttackRelease("16n", time, v); break;
      }
    },
    dispose() {
      [kick, snare, clap, hat, openHat].forEach((s) => { try { s.dispose(); } catch (e) { /* noop */ } });
    },
  };
}

function disposeSynths() {
  if (!synths) return;
  Object.entries(synths).forEach(([k, s]) => {
    try {
      if (k === "drums") { s.dispose && s.dispose(); }
      else { s.releaseAll && s.releaseAll(); s.dispose && s.dispose(); }
    } catch (e) { /* noop */ }
  });
  synths = null;
}

function midiToNote(m) {
  return Tone.Frequency(m, "midi").toNote();
}

export async function startPlayback(pattern, { onTick, loop = true, enabledLayers } = {}) {
  await Tone.start();
  stopPlayback();

  Tone.Transport.bpm.value = pattern.bpm;
  Tone.Transport.timeSignature = [4, 4];

  synths = {};
  for (const layer of Object.keys(LAYER_PRESETS)) {
    synths[layer] = LAYER_PRESETS[layer]();
    synths[layer].volume.value = LAYER_VOLUMES[layer];
  }
  synths.drums = buildDrumKit();

  const sixteenthSec = 60.0 / pattern.bpm / 4.0;
  const totalSteps = pattern.bars * 16;
  const loopEnd = totalSteps * sixteenthSec;

  Tone.Transport.loop = !!loop;
  Tone.Transport.loopStart = 0;
  Tone.Transport.loopEnd = loopEnd;

  scheduledIds = [];
  const enabled = enabledLayers || ["chords", "main_melody", "counter_melody", "pad", "texture", "drums"];

  for (const layer of enabled) {
    const notes = pattern.layers[layer] || [];
    for (const n of notes) {
      const t = n.start * sixteenthSec;
      const dur = Math.max(0.05, n.duration * sixteenthSec * 0.95);
      const id = Tone.Transport.schedule((time) => {
        try {
          if (layer === "drums") {
            synths.drums.triggerByMidi(n.midi, time, n.velocity || 100);
          } else {
            synths[layer].triggerAttackRelease(midiToNote(n.midi), dur, time, (n.velocity || 90) / 127);
          }
          if (onTick) {
            Tone.Draw.schedule(() => onTick(layer, n), time);
          }
        } catch (e) { /* noop */ }
      }, t);
      scheduledIds.push(id);
    }
  }

  Tone.Transport.position = 0;
  Tone.Transport.start();
}

export function stopPlayback() {
  try {
    Tone.Transport.stop();
    Tone.Transport.cancel(0);
  } catch (e) { /* noop */ }
  scheduledIds = [];
  disposeSynths();
}

export function isPlaying() {
  return Tone.Transport.state === "started";
}
