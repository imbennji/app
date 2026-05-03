import React from "react";
import { Slider } from "../ui/slider";
import { Switch } from "../ui/switch";
import { Section, FieldLabel } from "./Primitives";

export default function GrooveSection({ humanize, swing, onChangeHumanize, onChangeSwing }) {
  return (
    <Section title="Groove" testid="section-groove">
      <div className="flex items-center justify-between">
        <FieldLabel>Humanize</FieldLabel>
        <Switch
          data-testid="humanize-switch"
          checked={humanize}
          onCheckedChange={onChangeHumanize}
        />
      </div>
      <div className="space-y-2">
        <div className="flex items-center justify-between">
          <FieldLabel>Swing</FieldLabel>
          <span className="font-mono-tech text-cyan-300 text-xs" data-testid="swing-display">
            {Math.round((swing || 0) * 100)}%
          </span>
        </div>
        <Slider
          data-testid="swing-slider"
          min={0}
          max={0.5}
          step={0.02}
          value={[swing || 0]}
          onValueChange={(v) => onChangeSwing(v[0])}
        />
      </div>
    </Section>
  );
}
