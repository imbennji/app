# MIDIFORGE — Product Requirements Document

## Original Problem Statement
Build a MIDI melody and chord progression generator for modern music producers. Multi-genre (Trap, Pop, House, Techno) with key+emotion system, 4-chord progressions with inversions, 3-5 melody layers, piano-roll output, sound design suggestions, mood/complexity/humanize/swing controls. Output: BPM, Key+Emotion, Chord Progression, Melody Layers, Piano Roll Notes, Sound Suggestions. Goal: emotional, genre-accurate, loopable MIDI patterns ready to drag into FL Studio (or any DAW).

## Tech Stack
- **Backend**: FastAPI + MongoDB (motor), Python music engine (rule-based + AI hybrid)
- **AI**: Claude Sonnet 4.5 via Emergent Universal LLM Key (emergentintegrations)
- **MIDI**: `mido` library (real .mid files, multi-track)
- **Frontend**: React 19 + Tailwind + shadcn/ui + Tone.js (audio preview)

## Implemented (Feb 03, 2026 — v1.6)
### Iteration 8 — Code review fixes
- **`server.py:generate()` refactor** — split into 5 single-responsibility helpers: `_build_progression`, `_build_rule_layers`, `_build_melodies` (async), `_build_sound_design` (async), `_assemble_layers`. Same response shape, behaviourally identical, much easier to test/extend.
- **`audio.js` console cleanup** — added `const debug = process.env.NODE_ENV === 'development' ? console.debug : () => {}` shim; replaced all 8 `console.debug` calls. Production bundle has them stripped at build time by CRA.
- **React key fixes** — PianoRoll note keys/testids changed from `note-{layer}-{idx}` to stable `note-{layer}-{midi}-{start}`. Wiki Table component derives row key from row content + cell key from header name. Zero React duplicate-key warnings.
- **`use-toast.js` dep fix** — `useEffect` deps changed from `[state]` (would re-subscribe every render) to `[]` (correct mount-only listener registration).
- **Wiki scroll-spy** — explicit `eslint-disable react-hooks/exhaustive-deps` comment added (mount-only effect, SECTIONS is module constant).
- **Skipped (with rationale)**: `random→secrets` migration (the engine deliberately uses `random` for musical reproducibility — no security need); `Studio.jsx`/`PianoRoll.jsx`/`Transport.jsx`/`audio.js` size refactors (P2 backlog, no current bug, scope-heavy).
- New regression tests: `/app/backend/tests/test_iter8_refactor.py` (4 tests) + 21 iter6 drum tests still green = 25/25.

### Iteration 7 — Drum Stability System + Wiki page
- **Drum Stability System** (full rewrite of `GENRE_DRUM_RULES` + `_gen_*` helpers in `data.py` / `music_engine.py`):
  - **Locked base patterns** per genre — kicks, snare/clap, hats, open hats locked to fixed positions; variation only modifies AROUND the locked base (no random rewrites).
  - **Variation budget** mapped to complexity: simple=10%, medium=18%, complex=25%.
  - **Bar roles**: bars 1-2 = stable (locked only), bar 3 = light variation, bar 4 = fill (max variation, hat rolls, 808 splits). Repeats every 4 bars in 8-bar mode.
  - **Kick rules**: minimum 1/8 spacing, max-per-bar caps (Trap 3-5, Hiphop 2-4, Pop 2-3, House/Techno fixed at 4 on-grid). Optional kicks come from genre-specific groove **zones** (e.g. Trap zones = before/after snare = steps 6,7,9,10,11), never random off-grid placement.
  - **Snare rules**: locked positions never double-hit. Trap snare on beat 3 only; Hiphop/Pop/House/Techno on beats 2 & 4. Ghost notes <40% velocity, off main beats only, only on variation/fill bars.
  - **Hat rules**: locked base resolution per genre (Trap/Hiphop/Pop = 1/8, Techno = 1/16, House = offbeat). Hat rolls capped at 1-2/bar, max 1 beat length, no overlap, fill bars only.
  - Pre-existing iter6 drum tests updated; 6 new stability-spec tests added (kicks-on-grid, min-spacing, max-per-bar, snare-only-beat-3, bars-1-2-stable). 21/21 iter6_drums pass.
- **Wiki page** at `/wiki` (`Wiki.jsx`) — comprehensive in-app documentation:
  - 12 sections: Welcome, Quick Start, Controls Reference, Genres, Drum Stability System, Layers, AI Engine, Music Theory Primer, Groove & Humanize, Key & Mood, Export Workflow, Tips & FAQ.
  - Sticky sidebar nav with active-section scroll-spy.
  - Tables for genre BPM ranges, complexity → variation %, key/mood mapping.
  - "Back to Studio" link in header; "Wiki" button added to Transport bar (`data-testid='wiki-open-button'`).
  - React Router added to `App.js` with `/` and `/wiki` routes.
- **ControlPanel refactor finalised** — wired `control/Primitives.jsx`, `control/GenreSection.jsx`, `control/TempoSection.jsx`, `control/GrooveSection.jsx` into `ControlPanel.jsx`. Fixed broken `../lib/utils` import path in `Primitives.jsx`. `TacticalButton` reused for mood/bars/complexity grids.

## Implemented (Feb 03, 2026 — v1.5)
### Iteration 6 features — Drum overhaul
- **Probabilistic drum generator** — replaced fixed `DRUM_PATTERNS` with `GENRE_DRUM_RULES` that samples from kick pools, snare ghost pools, perc pools and hat-density options each call. Every generation produces a slightly different pattern that still respects genre rules.
- **Per-genre rules**: trap (off-grid bouncy kicks 1/4 chance shifted by .25/.5, clap+snare layer, 1/16 or 1/32 hats with rolls, 808), hiphop (laid-back 2-kick groove, dusty 2&4 snare, ghost notes 22%, 1/8 or 1/16 hats), pop (clean 1&3 kick, straight 1/8 hats), house (4-on-floor kick, off-beat-only 1/16 hats, clap on 2&4, open hats between kicks), techno (driving 4-on-floor, minimal noise snare, 1/16 metallic hats, industrial perc).
- **Bar variation** — bar 4 (and last bar of every 4-bar group in 8-bar mode) gets a fill: extra kick, hat roll on last beat, ghost snare/clap on the "+ of 4", optional 2-hit 808 slide.
- **Velocity jitter** per hit; hat density randomised per pattern from genre-weighted options.
- **Drum Sound Suggestions** — new top-level `drum_sound_design` field with per-element `{kick, snare, hat, open_hat, perc, 808}` sound descriptions (type/tone/role) tailored per genre (e.g. trap kick = "punchy 808 kick / distorted, long tail", house kick = "deep round kick / warm sub-heavy / 4-on-the-floor").
- **New "DRUM SOUND SUGGESTIONS" panel** rendered below the existing Sound Design row, with 6 color-coded element cards (kick/snare/hat/open-hat/perc/808-sub).

### Iteration 5 features
- **Simplified instrument selector** to piano + guitar families only (5 instruments: piano, electric_piano, rhodes, guitar_acoustic, guitar_clean). Each has a `family` and a `melody_preset` ("bell" for piano, "pluck" for guitar)
- **Family-aware main melody** — picking a piano-family instrument routes main melody to a bell-style AMSynth + ping-pong delay; picking guitar routes it to Tone.PluckSynth + reverb. Sound design's main_melody.type also updates ("soft bell lead" vs "guitar pluck lead")
- **"love" mood** — added to MOODS list; new romantic chord progressions (Major: I-vi-IV-V, IV-V-iii-vi, I-V-vi-iii; Minor: i-VI-iv-V, i-iv-VII-III, VI-III-i-iv); warm keys (D minor, A minor, C# minor, E minor, A major, F major, E major) tagged with "love" for mood-based picking
- **Proper enharmonic chord spelling** — F major / D minor / G minor now show flats (Bb, Eb) instead of sharps (A#, D#); F# minor and other sharp keys still render with sharps. Frontend chord card note labels match the same flat/sharp rule via shared `keyUsesFlats` helper

### Iteration 4 features
- **Renamed `rap` → `hiphop`** (official genre name) everywhere; hiphop drum pattern now uses **snare** (not clap) per genre convention
- **Real drum samples** from `tonejs.github.io/audio/drum-samples/` — `acoustic-kit` (hiphop, pop), `Kit8` (trap), `breakbeat13` (house), `CR78` (techno). Massive sound-quality jump over synthesized drums; 808 still synthesized as MonoSynth (pitched), clap synthesized via NoiseSynth
- **Instrument selector** — 9 instrument types (piano / electric_piano / rhodes / guitar_acoustic / guitar_clean / synth_pluck / synth_lead / synth_keys / bell), each genre exposes only its idiomatic subset; auto-resets to genre default on genre change
- **Instrument drives**: GM program in MIDI export (chords track always; main_melody too if lead-style), Tone.js preview synth (Casio piano sampler for `piano`, FMSynth+chorus for `rhodes`, PluckSynth for guitar, AMSynth for bell, etc.), and overrides `sound_design.chords.type` with the instrument label
- **Genre-aware Tone.js synths** — main melody / counter / pad / texture sound shifts per genre (e.g. trap/hiphop melody has higher harmonicity)

### Iteration 3 features
- **Rap genre** — BPM 70-100 (default 88), sparse head-nodding feel, 808-driven low end, hat rolls
- **Accurate drum patterns per genre** — kick, snare/clap (genre-specific), closed hat with 1/32 rolls (fractional steps), open hat, perc/rim, 808 sub-bass following chord roots
- **Pitched 808 sub-bass** — drum_role="808" notes are pitched (chord-root C1-B1 range); split onto MIDI channel 5 (Synth Bass program 38) in combined export, separate `bass_808.mid` in per-layer zip
- **Realistic Tone.js synths** — FMSynth electric piano (chords) + chorus, AMSynth bell-pluck lead (main melody) + ping-pong delay, fat-saw lush pad (pad) + reverb, FMSynth shimmer (texture) + feedback delay, MonoSynth sub-bass (808), layered snare body+noise, dedicated cowbell perc; master limiter + reverb send
- **Remix Layer feature** — `POST /api/remix/{id}` regenerates ONE layer (main_melody / counter_melody / chords / drums) keeping rest intact; refresh-icon UI buttons next to each remixable layer in transport bar; remix-chords cascades to pad/texture/drums

### Iteration 2 features
- **7th-chord toggle (`extended_harmony`)** — upgrades triads to maj7/min7/dom7/m7b5 (dominant-7 on V, m7b5 on vii°)
- **Per-chord rhythmic variation** — each genre has `chord_variations` array; bar 4 differs subtly from bars 1-3 for tension before loop
- **Drum pattern generator** — genre-matched groove (kick/snare/clap/hat/open-hat) on GM channel 9; trap triplet hats, house 4-on-floor + clap, techno driving kick, pop backbeat
- **Shareable URLs** — `?id=<uuid>` query param; copy-to-clipboard share button; auto-load on page mount
- **DAW export presets** — Download dropdown: "Combined .mid" (FL Studio drag-once) or "Per-Layer .zip" (Ableton/Logic; one .mid per layer + combined)
- **Drums layer** added to UI (red `#EF4444`), Tone.js drum kit (Membrane/Noise/Metal synths), 6th sound-design card

### Iteration 1 (MVP)
- Music theory engine: 12 keys, 4 genres, 5 moods, smooth voice-leading via inversions
- Hybrid AI: Strict / Balanced / Creative modes (Claude Sonnet 4.5)
- 5 melody layers + chord layer + (now) drum layer
- Multi-track MIDI export, MongoDB history
### Backend
- Music theory engine: 12 keys (Major/Natural Minor) with emotional tags, 4 genres with BPM ranges & rhythm grids
- 4-chord roman-numeral progressions per mood (sad/dark/happy/ambient/aggressive)
- Smooth voice-leading via inversions
- 5 layers: chords, main_melody, counter_melody, pad, texture (octave-separated)
- Hybrid AI engine: Strict (rules), Balanced (AI main melody), Creative (AI main + counter + sound design)
- Humanize + Swing groove controls
- Multi-track MIDI export with GM program assignments
- MongoDB persistence + history endpoints

### Frontend
- Studio dashboard layout: 320px control sidebar + main piano-roll stage
- SVG piano roll with color-coded layers, chord progression cards, sound design grid
- Tone.js polyphonic playback with 5 distinct synths per layer + loop transport
- MIDI file download (drag-to-DAW)
- History drawer with load/delete

### Endpoints
- `GET  /api/options` — genres, keys, moods, complexities, modes
- `POST /api/generate` — full pattern with MIDI base64
- `GET  /api/history` — recent patterns (lightweight)
- `GET  /api/history/{id}` — full pattern with layers
- `GET  /api/midi/{id}` — `.mid` file download
- `DELETE /api/history/{id}`

## P1 Backlog (next iteration)
- MIDI velocity curve / step editor in piano roll
- Chord substitution suggestions (tritone, secondary dominants)
- Tempo-tap (BPM by tap)
- Save favorites / star patterns

## P2 Backlog
- User accounts + favourites
- Remix-from-existing (load a pattern, regenerate one layer)
- Real-time collaboration
- Browser MIDI-out so users can play patterns through external synths

## Known Limitations
- AI main melody can take 3-8s in Balanced/Creative modes (LLM latency)
- Chord display uses simplified note names (e.g. "D#" vs "Eb" — harmonically correct, enharmonically simple)
