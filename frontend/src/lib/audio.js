import * as Tone from "tone";

let synths = null;
let scheduledIds = [];
let masterFx = null;

function buildMasterFx() {
  // Master bus: subtle bus compression + master limiter
  const reverb = new Tone.Reverb({ decay: 2.2, wet: 0.18 }).toDestination();
  const compressor = new Tone.Compressor({ threshold: -18, ratio: 3, attack: 0.01, release: 0.1 }).connect(reverb);
  const limiter = new Tone.Limiter(-0.5).connect(compressor);
  return { input: limiter, reverb, compressor, limiter };
}

function disposeFx() {
  if (!masterFx) return;
  try { masterFx.reverb.dispose(); masterFx.compressor.dispose(); masterFx.limiter.dispose(); } catch (e) { /* noop */ }
  masterFx = null;
}

// Genre-aware synth presets producing more idiomatic sounds matching sound design.
function buildLayerSynth(layer, genre) {
  const dest = masterFx.input;
  switch (layer) {
    case "chords": {
      // Warm electric-piano feel: FMSynth + chorus
      const chorus = new Tone.Chorus({ frequency: 0.6, delayTime: 4, depth: 0.4, wet: 0.25 }).start().connect(dest);
      const synth = new Tone.PolySynth(Tone.FMSynth, {
        harmonicity: 2.0,
        modulationIndex: 4,
        oscillator: { type: "sine" },
        modulation: { type: "triangle" },
        envelope: { attack: 0.01, decay: 0.6, sustain: 0.3, release: 0.9 },
        modulationEnvelope: { attack: 0.02, decay: 0.4, sustain: 0.2, release: 0.5 },
      }).connect(chorus);
      synth.volume.value = -10;
      synth._fx = [chorus];
      return synth;
    }
    case "main_melody": {
      // Bell pluck lead: AMSynth + ping-pong delay
      const delay = new Tone.PingPongDelay({ delayTime: "8n", feedback: 0.18, wet: 0.22 }).connect(dest);
      const filter = new Tone.Filter({ type: "lowpass", frequency: 6000 }).connect(delay);
      const synth = new Tone.PolySynth(Tone.AMSynth, {
        harmonicity: 3.0,
        oscillator: { type: "triangle" },
        modulation: { type: "square" },
        envelope: { attack: 0.005, decay: 0.25, sustain: 0.2, release: 0.55 },
        modulationEnvelope: { attack: 0.005, decay: 0.15, sustain: 0.1, release: 0.3 },
      }).connect(filter);
      synth.volume.value = -7;
      synth._fx = [filter, delay];
      return synth;
    }
    case "counter_melody": {
      // Soft mallet / vibraphone-ish
      const reverb = new Tone.Reverb({ decay: 1.4, wet: 0.18 }).connect(dest);
      const synth = new Tone.PolySynth(Tone.Synth, {
        oscillator: { type: "sine" },
        envelope: { attack: 0.002, decay: 0.4, sustain: 0.0, release: 0.6 },
      }).connect(reverb);
      synth.volume.value = -14;
      synth._fx = [reverb];
      return synth;
    }
    case "pad": {
      // Lush analog pad: detuned saws + slow attack + LP filter + reverb
      const reverb = new Tone.Reverb({ decay: 4.5, wet: 0.45 }).connect(dest);
      const filter = new Tone.Filter({ type: "lowpass", frequency: 1800, Q: 1 }).connect(reverb);
      const synth = new Tone.PolySynth(Tone.Synth, {
        oscillator: { type: "fatsawtooth", count: 3, spread: 22 },
        envelope: { attack: 0.7, decay: 0.4, sustain: 0.8, release: 1.8 },
      }).connect(filter);
      synth.volume.value = -18;
      synth._fx = [filter, reverb];
      return synth;
    }
    case "texture": {
      // Shimmer arp: bright bell with delay
      const delay = new Tone.FeedbackDelay({ delayTime: "16n", feedback: 0.32, wet: 0.35 }).connect(dest);
      const synth = new Tone.PolySynth(Tone.FMSynth, {
        harmonicity: 7,
        modulationIndex: 12,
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

// Build a more realistic drum kit
function buildDrumKit() {
  const dest = masterFx.input;

  // Kick: punchy membrane
  const kickComp = new Tone.Compressor({ threshold: -10, ratio: 4 }).connect(dest);
  const kick = new Tone.MembraneSynth({
    pitchDecay: 0.04,
    octaves: 4,
    oscillator: { type: "sine" },
    envelope: { attack: 0.001, decay: 0.35, sustain: 0.0, release: 0.25 },
  }).connect(kickComp);
  kick.volume.value = -2;

  // 808: deep sub bass — long sustain, sine wave, pitched per chord
  const sub808 = new Tone.MonoSynth({
    oscillator: { type: "sine" },
    envelope: { attack: 0.002, decay: 0.6, sustain: 0.85, release: 0.8 },
    filter: { Q: 1, type: "lowpass", rolloff: -24 },
    filterEnvelope: { attack: 0.001, decay: 0.4, sustain: 0.7, release: 0.4, baseFrequency: 80, octaves: 1.5 },
  }).connect(dest);
  sub808.volume.value = -4;

  // Snare: noise + tonal body
  const snareNoise = new Tone.NoiseSynth({
    noise: { type: "white" },
    envelope: { attack: 0.001, decay: 0.18, sustain: 0.0, release: 0.04 },
  }).connect(dest);
  snareNoise.volume.value = -6;
  const snareBody = new Tone.MembraneSynth({
    pitchDecay: 0.02, octaves: 2,
    envelope: { attack: 0.001, decay: 0.08, sustain: 0.0, release: 0.05 },
  }).connect(dest);
  snareBody.volume.value = -12;

  // Clap: pink noise short
  const clap = new Tone.NoiseSynth({
    noise: { type: "pink" },
    envelope: { attack: 0.002, decay: 0.16, sustain: 0.0, release: 0.05 },
  }).connect(dest);
  clap.volume.value = -8;

  // Closed hat: very short metal
  const hatClosed = new Tone.MetalSynth({
    envelope: { attack: 0.001, decay: 0.04, release: 0.005 },
    harmonicity: 5.1,
    modulationIndex: 32,
    resonance: 6000,
    octaves: 1.5,
  }).connect(dest);
  hatClosed.volume.value = -25;

  // Open hat: longer metal
  const hatOpen = new Tone.MetalSynth({
    envelope: { attack: 0.001, decay: 0.4, release: 0.18 },
    harmonicity: 5.1,
    modulationIndex: 32,
    resonance: 5000,
    octaves: 1.5,
  }).connect(dest);
  hatOpen.volume.value = -28;

  // Perc / cowbell-ish for accents
  const perc = new Tone.MetalSynth({
    envelope: { attack: 0.001, decay: 0.06, release: 0.02 },
    harmonicity: 3.1,
    modulationIndex: 16,
    resonance: 1200,
    octaves: 0.8,
  }).connect(dest);
  perc.volume.value = -22;

  // Rim
  const rim = new Tone.MetalSynth({
    envelope: { attack: 0.001, decay: 0.05, release: 0.01 },
    harmonicity: 8.0,
    modulationIndex: 24,
    resonance: 2400,
    octaves: 1.2,
  }).connect(dest);
  rim.volume.value = -24;

  return {
    triggerByNote(note, time) {
      const role = note.drum_role;
      const v = (note.velocity || 100) / 127;
      const midiPitch = note.midi;
      try {
        if (role === "808") {
          // Pitched sub-bass — play actual midi pitch
          const pitch = Tone.Frequency(midiPitch, "midi").toNote();
          sub808.triggerAttackRelease(pitch, Math.max(0.1, note.duration * (60 / Tone.Transport.bpm.value / 4) * 0.95), time, v);
        } else if (role === "kick" || midiPitch === 36) {
          kick.triggerAttackRelease("C2", "8n", time, v);
        } else if (role === "snare" || midiPitch === 38) {
          snareNoise.triggerAttackRelease("16n", time, v);
          snareBody.triggerAttackRelease("D2", "32n", time, v * 0.6);
        } else if (role === "clap" || midiPitch === 39) {
          clap.triggerAttackRelease("16n", time, v);
        } else if (role === "rim" || midiPitch === 37) {
          rim.triggerAttackRelease("32n", time, v * 0.8);
        } else if (role === "open_hat" || midiPitch === 46) {
          hatOpen.triggerAttackRelease("8n", time, v * 0.7);
        } else if (role === "perc" || midiPitch === 56) {
          perc.triggerAttackRelease("16n", time, v * 0.7);
        } else {
          // default closed hat
          hatClosed.triggerAttackRelease("32n", time, v * 0.8);
        }
      } catch (e) { /* noop */ }
    },
    dispose() {
      [kick, kickComp, sub808, snareNoise, snareBody, clap, hatClosed, hatOpen, perc, rim].forEach((s) => {
        try { s.dispose(); } catch (e) { /* noop */ }
      });
    },
  };
}

function disposeSynths() {
  if (!synths) return;
  Object.entries(synths).forEach(([k, s]) => {
    try {
      if (k === "drums") { s.dispose && s.dispose(); }
      else {
        s.releaseAll && s.releaseAll();
        if (s._fx) s._fx.forEach((fx) => { try { fx.dispose(); } catch (e) { /* noop */ } });
        s.dispose && s.dispose();
      }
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

  masterFx = buildMasterFx();

  synths = {};
  for (const layer of ["chords", "main_melody", "counter_melody", "pad", "texture"]) {
    synths[layer] = buildLayerSynth(layer, pattern.genre);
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
            synths.drums.triggerByNote(n, time);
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
  disposeFx();
}

export function isPlaying() {
  return Tone.Transport.state === "started";
}
