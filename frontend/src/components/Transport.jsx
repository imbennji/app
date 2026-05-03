import React from "react";
import { Play, Square, Download, History as HistoryIcon, Repeat } from "lucide-react";
import { cn } from "../lib/utils";
import { Switch } from "./ui/switch";
import { LAYER_COLORS, LAYER_LABELS } from "../lib/constants";

export default function Transport({
  pattern, isPlaying, onPlay, onStop, onDownload,
  loop, setLoop, visibleLayers, toggleLayer, onOpenHistory
}) {
  const disabled = !pattern;
  return (
    <div className="border-b border-zinc-800/70 bg-[#0c0c0e] px-5 py-3 flex items-center gap-4 flex-wrap" data-testid="transport-bar">
      {/* Logo */}
      <div className="flex items-center gap-2 pr-4 mr-2 border-r border-zinc-800">
        <div className="w-7 h-7 bg-cyan-400 flex items-center justify-center rounded-tactical">
          <span className="font-display font-black text-black text-sm">M</span>
        </div>
        <div>
          <div className="font-display font-black tracking-tight text-zinc-100 text-base leading-none">MIDIFORGE</div>
          <div className="font-mono-tech text-[9px] text-zinc-500 uppercase tracking-wider">v1.0 · daw-ready</div>
        </div>
      </div>

      {/* Transport buttons */}
      <button
        data-testid="play-button"
        onClick={onPlay}
        disabled={disabled || isPlaying}
        className={cn(
          "w-10 h-10 flex items-center justify-center border btn-tactical rounded-tactical",
          isPlaying
            ? "bg-cyan-400 text-black border-cyan-300"
            : "border-zinc-800 text-zinc-300 hover:border-cyan-400 hover:text-cyan-300",
          disabled && "opacity-40 cursor-not-allowed"
        )}
      >
        <Play size={18} strokeWidth={1.5} fill={isPlaying ? "currentColor" : "none"} />
      </button>
      <button
        data-testid="stop-button"
        onClick={onStop}
        disabled={disabled || !isPlaying}
        className={cn(
          "w-10 h-10 flex items-center justify-center border btn-tactical rounded-tactical",
          "border-zinc-800 text-zinc-300 hover:border-zinc-500",
          (disabled || !isPlaying) && "opacity-40 cursor-not-allowed"
        )}
      >
        <Square size={16} strokeWidth={1.5} fill="currentColor" />
      </button>
      <button
        data-testid="loop-toggle"
        onClick={() => setLoop(!loop)}
        className={cn(
          "w-10 h-10 flex items-center justify-center border btn-tactical rounded-tactical",
          loop ? "border-cyan-400 text-cyan-300" : "border-zinc-800 text-zinc-500 hover:border-zinc-500"
        )}
      >
        <Repeat size={16} strokeWidth={1.5} />
      </button>

      {/* Pattern info */}
      {pattern ? (
        <div className="flex items-center gap-5 ml-2 border-l border-zinc-800 pl-5" data-testid="pattern-info">
          <Stat label="BPM" value={pattern.bpm} testid="info-bpm" />
          <Stat label="KEY" value={pattern.key} accent testid="info-key" />
          <Stat label="GENRE" value={pattern.genre.toUpperCase()} testid="info-genre" />
          <Stat label="BARS" value={pattern.bars} testid="info-bars" />
          <Stat label="MODE" value={pattern.creativity_mode.toUpperCase()} testid="info-mode" />
        </div>
      ) : (
        <div className="ml-2 border-l border-zinc-800 pl-5 text-zinc-500 font-mono-tech text-xs">
          NO PATTERN LOADED
        </div>
      )}

      <div className="flex-1" />

      {/* Layer toggles */}
      {pattern && (
        <div className="flex items-center gap-3" data-testid="layer-toggles">
          {Object.keys(LAYER_LABELS).map((l) => (
            <label key={l} className="flex items-center gap-1.5 cursor-pointer select-none">
              <Switch
                data-testid={`layer-toggle-${l}`}
                checked={visibleLayers.has(l)}
                onCheckedChange={() => toggleLayer(l)}
              />
              <span
                className="font-mono-tech text-[10px] uppercase tracking-wider"
                style={{ color: visibleLayers.has(l) ? LAYER_COLORS[l] : "#52525B" }}
              >
                {LAYER_LABELS[l]}
              </span>
            </label>
          ))}
        </div>
      )}

      {/* History + Download */}
      <button
        data-testid="history-open-button"
        onClick={onOpenHistory}
        className="px-3 h-10 flex items-center gap-2 border border-zinc-800 text-zinc-300 hover:border-zinc-500 btn-tactical font-mono-tech text-xs uppercase tracking-wider rounded-tactical"
      >
        <HistoryIcon size={14} strokeWidth={1.5} /> History
      </button>
      <button
        data-testid="download-button"
        onClick={onDownload}
        disabled={disabled}
        className={cn(
          "px-4 h-10 flex items-center gap-2 border font-mono-tech text-xs uppercase tracking-wider btn-tactical rounded-tactical",
          "bg-cyan-400 text-black border-cyan-300 hover:bg-cyan-300",
          disabled && "opacity-40 cursor-not-allowed"
        )}
      >
        <Download size={14} strokeWidth={2} /> Download .MID
      </button>
    </div>
  );
}

const Stat = ({ label, value, accent, testid }) => (
  <div className="flex flex-col leading-tight" data-testid={testid}>
    <span className="text-[9px] font-mono-tech text-zinc-500 tracking-[0.15em] uppercase">{label}</span>
    <span className={cn("font-mono-tech font-bold text-sm", accent ? "text-cyan-300" : "text-zinc-200")}>
      {value}
    </span>
  </div>
);
