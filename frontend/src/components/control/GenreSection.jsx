import React from "react";
import { Section, FieldLabel, TacticalButton } from "./Primitives";

export default function GenreSection({ genres, current, onChange, currentGenreObj }) {
  return (
    <Section title="Genre" testid="section-genre">
      <div className="grid grid-cols-2 gap-2">
        {genres.map((g) => (
          <TacticalButton
            key={g.id}
            testid={`genre-${g.id}`}
            active={current === g.id}
            onClick={() => onChange(g.id)}
            className="px-3 py-2.5 text-left"
          >
            <div className="font-bold uppercase">{g.id}</div>
            <div className="text-[9px] text-zinc-500 mt-0.5">{g.bpm_range[0]}–{g.bpm_range[1]} BPM</div>
          </TacticalButton>
        ))}
      </div>
      <div className="text-[10px] text-zinc-600 italic font-mono-tech">{currentGenreObj.description}</div>
    </Section>
  );
}

export const _ = FieldLabel; // keep helper exported for symmetry
