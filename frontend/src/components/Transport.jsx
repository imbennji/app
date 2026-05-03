import React from "react";
import { Link } from "react-router-dom";
import { Play, Square, Download, History as HistoryIcon, Repeat, Share2, ChevronDown, FileMusic, FileArchive, RefreshCw, BookOpenText } from "lucide-react";
import { cn } from "../lib/utils";
import { Switch } from "./ui/switch";
import { LAYER_COLORS, LAYER_LABELS } from "../lib/constants";
import {
  DropdownMenu, DropdownMenuTrigger, DropdownMenuContent, DropdownMenuItem
} from "./ui/dropdown-menu";

const REMIXABLE = new Set(["main_melody", "counter_melody", "chords", "drums"]);

export default function Transport({
  pattern, isPlaying, onPlay, onStop, onDownload, onDownloadZip, onShare,
  loop, setLoop, visibleLayers, toggleLayer, onOpenHistory, onRemix, remixing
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
          <div className="font-mono-tech text-[9px] text-zinc-500 uppercase tracking-wider">v1.1 · daw-ready</div>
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
        <div className="flex items-center gap-3 flex-wrap" data-testid="layer-toggles">
          {Object.keys(LAYER_LABELS).map((l) => (
            <div key={l} className="flex items-center gap-1.5">
              <Switch
                data-testid={`layer-toggle-${l}`}
                checked={visibleLayers.has(l)}
                onCheckedChange={() => toggleLayer(l)}
              />
              <span
                className="font-mono-tech text-[10px] uppercase tracking-wider select-none"
                style={{ color: visibleLayers.has(l) ? LAYER_COLORS[l] : "#52525B" }}
              >
                {LAYER_LABELS[l]}
              </span>
              {REMIXABLE.has(l) && (
                <button
                  data-testid={`remix-${l}`}
                  onClick={() => onRemix && onRemix(l)}
                  disabled={remixing}
                  title={`Remix ${LAYER_LABELS[l]}`}
                  className={cn(
                    "w-5 h-5 flex items-center justify-center text-zinc-600 hover:text-cyan-300 disabled:opacity-30",
                  )}
                >
                  <RefreshCw size={11} strokeWidth={2} className={remixing === l ? "animate-spin" : ""} />
                </button>
              )}
            </div>
          ))}
        </div>
      )}

      <div className="flex items-center gap-2 ml-2">
        <button
          data-testid="share-button"
          onClick={onShare}
          disabled={disabled}
          className={cn(
            "px-3 h-10 flex items-center gap-2 border font-mono-tech text-xs uppercase tracking-wider btn-tactical rounded-tactical",
            "border-zinc-800 text-zinc-300 hover:border-cyan-400 hover:text-cyan-300",
            disabled && "opacity-40 cursor-not-allowed"
          )}
        >
          <Share2 size={14} strokeWidth={1.5} /> Share
        </button>
        <button
          data-testid="history-open-button"
          onClick={onOpenHistory}
          className="px-3 h-10 flex items-center gap-2 border border-zinc-800 text-zinc-300 hover:border-zinc-500 btn-tactical font-mono-tech text-xs uppercase tracking-wider rounded-tactical"
        >
          <HistoryIcon size={14} strokeWidth={1.5} /> History
        </button>

        <Link
          to="/wiki"
          data-testid="wiki-open-button"
          className="px-3 h-10 flex items-center gap-2 border border-zinc-800 text-zinc-300 hover:border-cyan-400 hover:text-cyan-300 btn-tactical font-mono-tech text-xs uppercase tracking-wider rounded-tactical"
        >
          <BookOpenText size={14} strokeWidth={1.5} /> Wiki
        </Link>

        <DropdownMenu>
          <DropdownMenuTrigger asChild>
            <button
              data-testid="download-menu-button"
              disabled={disabled}
              className={cn(
                "px-4 h-10 flex items-center gap-2 border font-mono-tech text-xs uppercase tracking-wider btn-tactical rounded-tactical",
                "bg-cyan-400 text-black border-cyan-300 hover:bg-cyan-300",
                disabled && "opacity-40 cursor-not-allowed"
              )}
            >
              <Download size={14} strokeWidth={2} /> Download
              <ChevronDown size={12} strokeWidth={2} />
            </button>
          </DropdownMenuTrigger>
          <DropdownMenuContent align="end" className="bg-[#121214] border-zinc-800">
            <DropdownMenuItem
              data-testid="download-combined"
              onClick={onDownload}
              className="cursor-pointer focus:bg-zinc-800/60"
            >
              <FileMusic size={14} strokeWidth={1.5} className="mr-2 text-cyan-300" />
              <div>
                <div className="font-mono-tech text-xs">Combined .mid</div>
                <div className="font-mono-tech text-[10px] text-zinc-500">FL Studio · drag-once</div>
              </div>
            </DropdownMenuItem>
            <DropdownMenuItem
              data-testid="download-zip"
              onClick={onDownloadZip}
              className="cursor-pointer focus:bg-zinc-800/60"
            >
              <FileArchive size={14} strokeWidth={1.5} className="mr-2 text-orange-300" />
              <div>
                <div className="font-mono-tech text-xs">Per-Layer .zip</div>
                <div className="font-mono-tech text-[10px] text-zinc-500">Ableton/Logic · one .mid per layer</div>
              </div>
            </DropdownMenuItem>
          </DropdownMenuContent>
        </DropdownMenu>
      </div>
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
