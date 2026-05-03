import React from "react";
import { Drum, Volume2, CircleDot, Music4, Sparkles, Waves } from "lucide-react";

const DRUM_ICONS = {
  kick:     Drum,
  snare:    Volume2,
  hat:      Music4,
  open_hat: Waves,
  perc:     CircleDot,
  "808":    Sparkles,
};

const DRUM_LABELS = {
  kick:     "Kick",
  snare:    "Snare / Clap",
  hat:      "Hi-Hat",
  open_hat: "Open Hat",
  perc:     "Percussion",
  "808":    "808 Sub",
};

const DRUM_COLORS = {
  kick:     "#EF4444",
  snare:    "#F97316",
  hat:      "#FACC15",
  open_hat: "#A3E635",
  perc:     "#06B6D4",
  "808":    "#A855F7",
};

export default function DrumSoundDesign({ pattern }) {
  if (!pattern || !pattern.drum_sound_design) return null;
  if (!pattern.drums_enabled) return null;
  const sd = pattern.drum_sound_design;
  const order = ["kick", "snare", "hat", "open_hat", "perc", "808"];
  const visible = order.filter((k) => sd[k]);

  return (
    <div className="border-t border-zinc-800/70 bg-[#0c0c0e] px-5 py-4" data-testid="drum-sound-design-panel">
      <div className="flex items-baseline justify-between mb-3">
        <h3 className="font-display font-black tracking-tight text-base text-zinc-200 uppercase">
          Drum Sound Suggestions
        </h3>
        <p className="font-mono-tech text-[10px] text-zinc-500 uppercase tracking-wider">
          {pattern.genre} · per-element drum tones
        </p>
      </div>
      <div className="grid grid-cols-2 sm:grid-cols-3 lg:grid-cols-6 gap-3">
        {visible.map((k) => {
          const Icon = DRUM_ICONS[k] || Drum;
          const data = sd[k];
          const color = DRUM_COLORS[k] || "#A1A1AA";
          return (
            <div
              key={k}
              data-testid={`drum-sd-${k}`}
              className="studio-card p-3 rounded-tactical relative overflow-hidden"
            >
              <div className="absolute top-0 left-0 right-0 h-0.5" style={{ background: color }} />
              <div className="flex items-center gap-2 mb-2">
                <Icon size={14} strokeWidth={1.5} style={{ color }} />
                <span className="font-mono-tech text-[10px] uppercase tracking-[0.15em] text-zinc-400">
                  {DRUM_LABELS[k] || k}
                </span>
              </div>
              <div className="font-display font-bold text-sm text-zinc-100 leading-tight mb-2">
                {data.type}
              </div>
              <Detail label="TONE" value={data.tone} />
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
