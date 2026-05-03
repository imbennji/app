import * as Tone from "tone";

let synths = null;
let scheduledIds = [];
let stopId = null;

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
};

function disposeSynths() {
  if (!synths) return;
  Object.values(synths).forEach((s) => {
    try { s.releaseAll && s.releaseAll(); s.dispose && s.dispose(); } catch (e) { /* noop */ }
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

  const sixteenthSec = 60.0 / pattern.bpm / 4.0;
  const totalSteps = pattern.bars * 16;
  const loopEnd = totalSteps * sixteenthSec;

  Tone.Transport.loop = !!loop;
  Tone.Transport.loopStart = 0;
  Tone.Transport.loopEnd = loopEnd;

  scheduledIds = [];
  const enabled = enabledLayers || ["chords", "main_melody", "counter_melody", "pad", "texture"];

  for (const layer of enabled) {
    const notes = pattern.layers[layer] || [];
    for (const n of notes) {
      const t = n.start * sixteenthSec;
      const dur = Math.max(0.05, n.duration * sixteenthSec * 0.95);
      const id = Tone.Transport.schedule((time) => {
        try {
          synths[layer].triggerAttackRelease(midiToNote(n.midi), dur, time, (n.velocity || 90) / 127);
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
  if (stopId !== null) {
    try { Tone.Transport.clear(stopId); } catch (e) { /* noop */ }
    stopId = null;
  }
  scheduledIds = [];
  disposeSynths();
}

export function isPlaying() {
  return Tone.Transport.state === "started";
}
