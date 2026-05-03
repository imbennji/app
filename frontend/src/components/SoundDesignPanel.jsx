import React from "react";
import { LAYER_COLORS, LAYER_LABELS } from "../lib/constants";
import { Music2, Mic, Layers, AudioLines, Sparkles, Drum } from "lucide-react";

const ICONS = {
  chords: Music2,
  main_melody: AudioLines,
  counter_melody: Mic,
  pad: Layers,
  texture: Sparkles,
  drums: Drum,
};

export default function SoundDesignPanel({ pattern }) {
  if (!pattern) return null;
  const sd = pattern.sound_design || {};
  const order = ["chords", "main_melody", "counter_melody", "pad", "texture", "drums"];

  return (
    <div className="border-t border-zinc-800/70 bg-[#0c0c0e] px-5 py-4" data-testid="sound-design-panel">
      <div className="flex items-baseline justify-between mb-3">
        <h3 className="font-display font-black tracking-tight text-base text-zinc-200 uppercase">Sound Design</h3>
        <p className="font-mono-tech text-[10px] text-zinc-500 uppercase tracking-wider">
          Suggested instrument types · plug into any synth/sampler
        </p>
      </div>
      <div className="grid grid-cols-1 md:grid-cols-2 lg:grid-cols-6 gap-3">
        {order.map((layer) => {
          const Icon = ICONS[layer];
          const data = sd[layer] || { type: "—", tone: "—", texture: "—", role: "—" };
          const color = LAYER_COLORS[layer];
          return (
            <div
              key={layer}
              data-testid={`sd-${layer}`}
              className="studio-card p-3 rounded-tactical relative overflow-hidden"
            >
              <div
                className="absolute top-0 left-0 right-0 h-0.5"
                style={{ background: color }}
              />
              <div className="flex items-center gap-2 mb-2">
                <Icon size={14} strokeWidth={1.5} style={{ color }} />
                <span className="font-mono-tech text-[10px] uppercase tracking-[0.15em] text-zinc-400">
                  {LAYER_LABELS[layer]}
                </span>
              </div>
              <div className="font-display font-bold text-sm text-zinc-100 leading-tight mb-2">
                {data.type}
              </div>
              <Detail label="TONE" value={data.tone} />
              <Detail label="TEXTURE" value={data.texture} />
              <Detail label="ROLE" value={data.role} />
            </div>
          );
        })}
      </div>
    </div>
  );
}

const Detail = ({ label, value }) => (
  <div className="mt-1.5">
    <div className="font-mono-tech text-[8.5px] tracking-[0.12em] text-zinc-600 uppercase">{label}</div>
    <div className="text-[11px] text-zinc-300 leading-snug">{value}</div>
  </div>
);
