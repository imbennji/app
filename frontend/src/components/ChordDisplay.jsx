import React from "react";
import { midiToName, keyUsesFlats } from "../lib/constants";

export default function ChordDisplay({ pattern }) {
  if (!pattern) return null;
  const useFlats = keyUsesFlats(pattern);
  const uniqueChords = [];
  const seen = new Set();
  for (const c of pattern.chords) {
    const key = c.degree + c.name;
    if (!seen.has(key)) {
      seen.add(key);
      uniqueChords.push(c);
    }
    if (uniqueChords.length >= 4) break;
  }

  return (
    <div className="border-t border-zinc-800/70 bg-[#0c0c0e] px-5 py-3.5" data-testid="chord-display">
      <div className="flex items-baseline gap-3 mb-2">
        <span className="font-mono-tech text-[10px] uppercase tracking-[0.18em] text-zinc-500">
          Progression
        </span>
        <span className="font-mono-tech text-[10px] text-zinc-600">
          {pattern.progression_roman.join("  ·  ")}
        </span>
        <span className="font-mono-tech text-[10px] text-zinc-600 ml-auto">
          {pattern.emotion}
        </span>
      </div>
      <div className="grid grid-cols-2 sm:grid-cols-4 gap-2">
        {uniqueChords.map((c, i) => (
          <div
            key={`${c.degree}-${c.name}-${i}`}
            data-testid={`chord-card-${i}`}
            className="chord-pill px-3 py-2 rounded-tactical flex items-baseline justify-between"
          >
            <div>
              <div className="font-mono-tech text-[9px] text-zinc-500 uppercase tracking-wider">
                Bar {i + 1} · {c.degree}
              </div>
              <div className="font-display font-black text-xl text-cyan-300 leading-none mt-0.5">
                {c.name}
              </div>
            </div>
            <div className="font-mono-tech text-[10px] text-zinc-500 text-right">
              {c.midi_notes.map((m) => midiToName(m, useFlats)).join("  ")}
            </div>
          </div>
        ))}
      </div>
    </div>
  );
}
