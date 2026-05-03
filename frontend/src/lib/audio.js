import * as Tone from "tone";

// Dev-only logger; stripped in production builds.
const debug = process.env.NODE_ENV === "development" ? console.debug : () => {};

let synths = null;
let scheduledIds = [];
let masterFx = null;
let drumKit = null;

const DRUM_KIT_BASE = "https://tonejs.github.io/audio/drum-samples/";
// Mapping genre -> drum sample kit on tonejs.github.io
const GENRE_KIT = {
  hiphop: "acoustic-kit",
  trap:   "Kit8",
  pop:    "acoustic-kit",
  house:  "breakbeat13",
  techno: "CR78",
};

function safeDispose(node) {
  try {
    node.dispose();
  } catch (err) {
    debug("[audio] dispose error:", err);
  }
}

function buildMasterFx() {
  const reverb = new Tone.Reverb({ decay: 2.4, wet: 0.16 }).toDestination();
  const compressor = new Tone.Compressor({ threshold: -16, ratio: 3, attack: 0.01, release: 0.12 }).connect(reverb);
  const limiter = new Tone.Limiter(-0.5).connect(compressor);
  return { input: limiter, reverb, compressor, limiter };
}

function disposeFx() {
  if (!masterFx) return;
  try {
    masterFx.reverb.dispose();
    masterFx.compressor.dispose();
    masterFx.limiter.dispose();
  } catch (err) {
    debug("[audio] disposeFx error:", err);
  }
  masterFx = null;
}

// Build a chord/melody synth from instrument tone_preset.
function buildInstrument(preset) {
  const dest = masterFx.input;
  switch (preset) {
    case "piano": {
      // Real-sample acoustic piano (Casio)
      const reverb = new Tone.Reverb({ decay: 1.4, wet: 0.18 }).connect(dest);
      const sampler = new Tone.Sampler({
        urls: { A1: "A1.mp3", A2: "A2.mp3", C2: "C2.mp3", D2: "D2.mp3", E2: "E2.mp3", F2: "F2.mp3", G2: "G2.mp3" },
        baseUrl: "https://tonejs.github.io/audio/casio/",
      }).connect(reverb);
      sampler.volume.value = -6;
      sampler._fx = [reverb];
      return sampler;
    }
    case "electric_piano":
    case "rhodes": {
      const chorus = new Tone.Chorus({ frequency: 0.7, delayTime: 4, depth: 0.45, wet: 0.3 }).start().connect(dest);
      const synth = new Tone.PolySynth(Tone.FMSynth, {
        harmonicity: 2.0,
        modulationIndex: 6,
        oscillator: { type: "sine" },
        modulation: { type: "triangle" },
        envelope: { attack: 0.005, decay: 0.7, sustain: 0.25, release: 1.2 },
        modulationEnvelope: { attack: 0.01, decay: 0.5, sustain: 0.2, release: 0.6 },
      }).connect(chorus);
      synth.volume.value = -8;
      synth._fx = [chorus];
      return synth;
    }
    case "guitar_acoustic":
    case "guitar_clean": {
      const reverb = new Tone.Reverb({ decay: 2.2, wet: 0.22 }).connect(dest);
      const synth = new Tone.PolySynth(Tone.PluckSynth, {
        attackNoise: 1,
        dampening: 4000,
        resonance: 0.85,
      }).connect(reverb);
      synth.volume.value = -4;
      synth._fx = [reverb];
      return synth;
    }
    case "synth_pluck": {
      const delay = new Tone.PingPongDelay({ delayTime: "8n", feedback: 0.18, wet: 0.18 }).connect(dest);
      const synth = new Tone.PolySynth(Tone.Synth, {
        oscillator: { type: "fattriangle", count: 2, spread: 12 },
        envelope: { attack: 0.002, decay: 0.18, sustain: 0.05, release: 0.4 },
      }).connect(delay);
      synth.volume.value = -8;
      synth._fx = [delay];
      return synth;
    }
    case "synth_lead": {
      const delay = new Tone.PingPongDelay({ delayTime: "16n", feedback: 0.22, wet: 0.25 }).connect(dest);
      const filter = new Tone.Filter({ type: "lowpass", frequency: 5000 }).connect(delay);
      const synth = new Tone.PolySynth(Tone.Synth, {
        oscillator: { type: "fatsawtooth", count: 3, spread: 20 },
        envelope: { attack: 0.005, decay: 0.2, sustain: 0.6, release: 0.5 },
      }).connect(filter);
      synth.volume.value = -10;
      synth._fx = [filter, delay];
      return synth;
    }
    case "synth_keys": {
      const reverb = new Tone.Reverb({ decay: 3.5, wet: 0.3 }).connect(dest);
      const synth = new Tone.PolySynth(Tone.Synth, {
        oscillator: { type: "fatsine", count: 3, spread: 16 },
        envelope: { attack: 0.05, decay: 0.4, sustain: 0.6, release: 1.4 },
      }).connect(reverb);
      synth.volume.value = -10;
      synth._fx = [reverb];
      return synth;
    }
    case "bell": {
      const delay = new Tone.PingPongDelay({ delayTime: "8n", feedback: 0.2, wet: 0.25 }).connect(dest);
      const synth = new Tone.PolySynth(Tone.AMSynth, {
        harmonicity: 3.5,
        oscillator: { type: "triangle" },
        modulation: { type: "square" },
        envelope: { attack: 0.005, decay: 0.4, sustain: 0.0, release: 0.6 },
        modulationEnvelope: { attack: 0.01, decay: 0.2, sustain: 0.0, release: 0.3 },
      }).connect(delay);
      synth.volume.value = -8;
      synth._fx = [delay];
      return synth;
    }
    default:
      return new Tone.PolySynth(Tone.Synth).connect(dest);
  }
}

// Genre-aware default synths for layers OTHER than the user-selected chord/melody instrument.
function buildLayerSynth(layer, genre) {
  const dest = masterFx.input;
  switch (layer) {
    case "main_melody": {
      // Genre + instrument-family-aware melody lead.
      const melodyPreset = (synths && synths.chords && synths.chords._melody_preset) || "bell";
      if (melodyPreset === "pluck") {
        const reverb = new Tone.Reverb({ decay: 1.6, wet: 0.18 }).connect(dest);
        const synth = new Tone.PolySynth(Tone.PluckSynth, {
          attackNoise: 0.6, dampening: 5500, resonance: 0.86,
        }).connect(reverb);
        synth.volume.value = -6;
        synth._fx = [reverb];
        return synth;
      }
      // Bell pluck (piano family default)
      const delay = new Tone.PingPongDelay({ delayTime: "8n", feedback: 0.18, wet: 0.22 }).connect(dest);
      const filter = new Tone.Filter({ type: "lowpass", frequency: 6500 }).connect(delay);
      const synth = new Tone.PolySynth(Tone.AMSynth, {
        harmonicity: genre === "trap" || genre === "hiphop" ? 4 : 3,
        oscillator: { type: "triangle" },
        modulation: { type: "square" },
        envelope: { attack: 0.004, decay: 0.22, sustain: 0.18, release: 0.5 },
        modulationEnvelope: { attack: 0.005, decay: 0.15, sustain: 0.1, release: 0.3 },
      }).connect(filter);
      synth.volume.value = -7;
      synth._fx = [filter, delay];
      return synth;
    }
    case "counter_melody": {
      const reverb = new Tone.Reverb({ decay: 1.2, wet: 0.2 }).connect(dest);
      const synth = new Tone.PolySynth(Tone.Synth, {
        oscillator: { type: "sine" },
        envelope: { attack: 0.002, decay: 0.4, sustain: 0.0, release: 0.6 },
      }).connect(reverb);
      synth.volume.value = -14;
      synth._fx = [reverb];
      return synth;
    }
    case "pad": {
      const reverb = new Tone.Reverb({ decay: 5, wet: 0.5 }).connect(dest);
      const filter = new Tone.Filter({ type: "lowpass", frequency: 1600, Q: 1 }).connect(reverb);
      const synth = new Tone.PolySynth(Tone.Synth, {
        oscillator: { type: "fatsawtooth", count: 3, spread: 24 },
        envelope: { attack: 0.8, decay: 0.4, sustain: 0.85, release: 2.0 },
      }).connect(filter);
      synth.volume.value = -20;
      synth._fx = [filter, reverb];
      return synth;
    }
    case "texture": {
      const delay = new Tone.FeedbackDelay({ delayTime: "16n", feedback: 0.32, wet: 0.35 }).connect(dest);
      const synth = new Tone.PolySynth(Tone.FMSynth, {
        harmonicity: 7, modulationIndex: 12,
        oscillator: { type: "sine" },
        envelope: { attack: 0.001, decay: 0.12, sustain: 0.0, release: 0.15 },
        modulationEnvelope: { attack: 0.001, decay: 0.08, sustain: 0.0, release: 0.1 },
      }).connect(delay);
      synth.volume.value = -22;
      synth._fx = [delay];
      return synth;
    }
    default:
      return new Tone.PolySynth(Tone.Synth).connect(dest);
  }
}

// Real-sample drum kit + synthesized 808 sub-bass + clap synth (samples have no clap)
function buildDrumKit(genre) {
  const dest = masterFx.input;
  const kit = GENRE_KIT[genre] || "acoustic-kit";
  const baseUrl = `${DRUM_KIT_BASE}${kit}/`;

  // Players for kick/snare/closed-hat/open-hat (we re-pitch hihat for openhat fall-back)
  const players = new Tone.Players({
    urls: { kick: "kick.mp3", snare: "snare.mp3", hihat: "hihat.mp3", tom1: "tom1.mp3", tom2: "tom2.mp3" },
    baseUrl,
  }).connect(dest);

  // Synthesized clap (since sample kits lack one)
  const clap = new Tone.NoiseSynth({
    noise: { type: "pink" },
    envelope: { attack: 0.002, decay: 0.18, sustain: 0.0, release: 0.05 },
  }).connect(dest);
  clap.volume.value = -8;

  // 808 sub-bass: pitched MonoSynth
  const sub808 = new Tone.MonoSynth({
    oscillator: { type: "sine" },
    envelope: { attack: 0.002, decay: 0.7, sustain: 0.85, release: 0.9 },
    filter: { Q: 1, type: "lowpass", rolloff: -24 },
    filterEnvelope: { attack: 0.001, decay: 0.4, sustain: 0.7, release: 0.4, baseFrequency: 90, octaves: 1.6 },
  }).connect(dest);
  sub808.volume.value = -3;

  // Map drum_role / GM-key -> { player_name, volume } for the sample-based hits.
  // Returning null means "use the closed-hat fallback".
  function resolveSampleHit(role, midiPitch, velocity) {
    if (role === "kick" || midiPitch === 36)         return { name: "kick",  volume: -2 };
    if (role === "snare" || midiPitch === 38)        return { name: "snare", volume: -3 + (velocity - 0.7) * 6 };
    if (role === "open_hat" || midiPitch === 46)     return { name: "hihat", volume: -8 };
    if (role === "perc" || midiPitch === 56)         return { name: "tom1",  volume: -10 };
    if (role === "rim" || midiPitch === 37)          return { name: "tom2",  volume: -12 };
    return { name: "hihat", volume: -14 }; // default closed hat
  }

  return {
    triggerByNote(note, time) {
      const role = note.drum_role;
      const v = (note.velocity || 100) / 127;
      const midiPitch = note.midi;

      // Pitched 808 path
      if (role === "808") {
        try {
          const pitch = Tone.Frequency(midiPitch, "midi").toNote();
          const dur = Math.max(0.1, note.duration * (60 / Tone.Transport.bpm.value / 4) * 0.95);
          sub808.triggerAttackRelease(pitch, dur, time, v);
        } catch (err) {
          debug("[audio] 808 trigger failed:", err);
        }
        return;
      }

      // Synthesized clap path (sample kits don't include claps)
      if (role === "clap" || midiPitch === 39) {
        try {
          clap.triggerAttackRelease("16n", time, v);
        } catch (err) {
          debug("[audio] clap trigger failed:", err);
        }
        return;
      }

      // Sample-based path (kick / snare / hat / perc / rim)
      const hit = resolveSampleHit(role, midiPitch, v);
      try {
        const p = players.player(hit.name);
        p.volume.value = hit.volume;
        p.start(time);
      } catch (err) {
        // Buffers may still be loading on the very first trigger
        debug(`[audio] sample '${hit.name}' not ready:`, err);
      }
    },
    async load() {
      // Tone.Players resolves when buffers are loaded
      await Tone.loaded();
    },
    dispose() {
      [players, clap, sub808].forEach(safeDispose);
    },
  };
}

function midiToNote(m) {
  return Tone.Frequency(m, "midi").toNote();
}

function disposeSynths() {
  if (!synths) return;
  Object.entries(synths).forEach(([k, s]) => {
    if (k === "drums") {
      if (s && s.dispose) safeDispose(s);
      return;
    }
    try {
      if (s.releaseAll) s.releaseAll();
    } catch (err) {
      debug("[audio] releaseAll error:", err);
    }
    if (s._fx) s._fx.forEach(safeDispose);
    if (s.dispose) safeDispose(s);
  });
  synths = null;
}

export async function startPlayback(pattern, { onTick, loop = true, enabledLayers } = {}) {
  await Tone.start();
  stopPlayback();

  Tone.Transport.bpm.value = pattern.bpm;
  Tone.Transport.timeSignature = [4, 4];

  masterFx = buildMasterFx();

  const tonePreset = pattern.instrument_data?.tone_preset || "rhodes";

  synths = {};
  // Chord layer uses the user-selected instrument
  synths.chords = buildInstrument(tonePreset);
  // Tag the melody preset on the chords synth so the main_melody builder picks the right tone
  synths.chords._melody_preset = pattern.instrument_data?.melody_preset || "bell";
  // Other layers use genre-aware defaults
  for (const layer of ["main_melody", "counter_melody", "pad", "texture"]) {
    synths[layer] = buildLayerSynth(layer, pattern.genre);
  }
  drumKit = buildDrumKit(pattern.genre);
  synths.drums = drumKit;

  // Wait for all sample buffers (drum kit + piano if used) to load before starting
  await Tone.loaded();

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
            synths.drums.triggerByNote(n, time);
          } else {
            synths[layer].triggerAttackRelease(midiToNote(n.midi), dur, time, (n.velocity || 90) / 127);
          }
          if (onTick) {
            Tone.Draw.schedule(() => onTick(layer, n), time);
          }
        } catch (err) {
          debug("[audio] schedule callback error:", err);
        }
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
  } catch (err) {
    debug("[audio] stopPlayback error:", err);
  }
  scheduledIds = [];
  disposeSynths();
  disposeFx();
  drumKit = null;
}

export function isPlaying() {
  return Tone.Transport.state === "started";
}
