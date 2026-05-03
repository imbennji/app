import React from "react";
import { Slider } from "../ui/slider";
import { Section, FieldLabel } from "./Primitives";

export default function TempoSection({ bpm, min, max, defaultBpm, onChange }) {
  const value = bpm || defaultBpm;
  return (
    <Section title="Tempo" testid="section-bpm">
      <div className="flex items-center justify-between">
        <FieldLabel>BPM</FieldLabel>
        <span className="font-mono-tech text-cyan-300 text-base font-bold" data-testid="bpm-display">
          {value}
        </span>
      </div>
      <Slider
        data-testid="bpm-slider"
        min={min}
        max={max}
        step={1}
        value={[value]}
        onValueChange={(v) => onChange(v[0])}
      />
    </Section>
  );
}
