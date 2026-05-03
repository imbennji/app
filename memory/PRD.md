# MIDIFORGE — Product Requirements Document

## Original Problem Statement
Build a MIDI melody and chord progression generator for modern music producers. Multi-genre (Trap, Pop, House, Techno) with key+emotion system, 4-chord progressions with inversions, 3-5 melody layers, piano-roll output, sound design suggestions, mood/complexity/humanize/swing controls. Output: BPM, Key+Emotion, Chord Progression, Melody Layers, Piano Roll Notes, Sound Suggestions. Goal: emotional, genre-accurate, loopable MIDI patterns ready to drag into FL Studio (or any DAW).

## Tech Stack
- **Backend**: FastAPI + MongoDB (motor), Python music engine (rule-based + AI hybrid)
- **AI**: Claude Sonnet 4.5 via Emergent Universal LLM Key (emergentintegrations)
- **MIDI**: `mido` library (real .mid files, multi-track)
- **Frontend**: React 19 + Tailwind + shadcn/ui + Tone.js (audio preview)

## Implemented (Feb 03, 2026)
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
- Per-chord rhythm variation (humanized chord stabs in trap/pop)
- 7th-chord & extended harmony toggle
- MIDI velocity curve editor
- Drag-to-rearrange chord progression
- Export individual layer .mid files (zip)
- Tempo-tap (BPM by tap)

## P2 Backlog
- User accounts + favourites
- Shareable pattern URLs (?id=)
- DAW-specific export presets (FL Studio, Ableton, Logic)
- Drum pattern generator (kick/snare/hat to match groove)
- Real-time collaboration

## Known Limitations
- AI main melody can take 3-8s in Balanced/Creative modes (LLM latency)
- Chord display uses simplified note names (e.g. "D#" vs "Eb" — harmonically correct, enharmonically simple)
