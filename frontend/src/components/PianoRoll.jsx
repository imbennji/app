import React, { useMemo, useEffect, useState } from "react";
import { LAYER_COLORS, LAYER_LABELS, midiToName } from "../lib/constants";

/**
 * Piano Roll Visualization (SVG, FL-Studio inspired).
 * Props:
 *   pattern: full pattern object with layers
 *   visibleLayers: set of layer names enabled
 *   playingNotes: { layer: noteObj } - currently triggered note for highlight
 */
export default function PianoRoll({ pattern, visibleLayers, playingNotes }) {
  const [hover, setHover] = useState(null);

  const data = useMemo(() => {
    if (!pattern) return null;
    const totalSteps = pattern.bars * 16;
    let allNotes = [];
    for (const layer of Object.keys(pattern.layers || {})) {
      if (!visibleLayers.has(layer)) continue;
      for (const n of pattern.layers[layer]) {
        allNotes.push({ ...n, layer });
      }
    }
    if (allNotes.length === 0) {
      return { totalSteps, allNotes, minMidi: 48, maxMidi: 84 };
    }
    let minMidi = Math.min(...allNotes.map((n) => n.midi)) - 1;
    let maxMidi = Math.max(...allNotes.map((n) => n.midi)) + 1;
    minMidi = Math.max(0, minMidi);
    maxMidi = Math.min(127, maxMidi);
    if (maxMidi - minMidi < 12) {
      maxMidi = minMidi + 12;
    }
    return { totalSteps, allNotes, minMidi, maxMidi };
  }, [pattern, visibleLayers]);

  if (!pattern || !data) {
    return (
      <div data-testid="piano-roll-empty" className="flex items-center justify-center h-full p-8 border border-zinc-800/60 bg-[#0c0c0e] grid-bg">
        <div className="text-center">
          <div className="font-display text-3xl font-black tracking-tight text-zinc-300 mb-2">PIANO ROLL</div>
          <div className="font-mono-tech text-xs text-zinc-500">Generate a pattern to see notes here</div>
        </div>
      </div>
    );
  }

  const { totalSteps, allNotes, minMidi, maxMidi } = data;
  const numKeys = maxMidi - minMidi + 1;
  const stepWidth = 28;
  const keyHeight = 16;
  const labelW = 56;
  const width = labelW + totalSteps * stepWidth;
  const height = numKeys * keyHeight;

  const isBlackKey = (m) => [1, 3, 6, 8, 10].includes(m % 12);

  return (
    <div className="w-full h-full overflow-auto bg-[#0c0c0e] border border-zinc-800/60 relative" data-testid="piano-roll">
      <svg width={width} height={height + 32} className="block">
        {/* Top bar/beat labels */}
        <g transform={`translate(${labelW}, 0)`}>
          {Array.from({ length: pattern.bars }).map((_, b) => (
            <g key={`bar-${b}`}>
              <rect x={b * 16 * stepWidth} y={0} width={16 * stepWidth} height={28} fill="#0f0f12" stroke="#27272A" />
              <text x={b * 16 * stepWidth + 8} y={18} fill="#A1A1AA" fontSize="11" fontFamily="JetBrains Mono">
                BAR {b + 1}
              </text>
              {/* beat ticks */}
              {[0, 4, 8, 12].map((q) => (
                <line
                  key={q}
                  x1={b * 16 * stepWidth + q * stepWidth}
                  y1={20}
                  x2={b * 16 * stepWidth + q * stepWidth}
                  y2={28}
                  stroke="#3F3F46"
                />
              ))}
            </g>
          ))}
        </g>

        <g transform={`translate(0, 32)`}>
          {/* Piano keys (left labels) */}
          {Array.from({ length: numKeys }).map((_, i) => {
            const m = maxMidi - i;
            const black = isBlackKey(m);
            const showLabel = m % 12 === 0; // only show C labels
            return (
              <g key={m}>
                <rect
                  x={0}
                  y={i * keyHeight}
                  width={labelW}
                  height={keyHeight}
                  fill={black ? "#18181B" : "#1F1F22"}
                  stroke="#27272A"
                />
                <text
                  x={6}
                  y={i * keyHeight + 11}
                  fill={showLabel ? "#A1A1AA" : "#52525B"}
                  fontSize={9}
                  fontFamily="JetBrains Mono"
                >
                  {midiToName(m)}
                </text>
              </g>
            );
          })}

          {/* Grid background */}
          <g transform={`translate(${labelW}, 0)`}>
            {Array.from({ length: numKeys }).map((_, i) => {
              const m = maxMidi - i;
              const black = isBlackKey(m);
              return (
                <rect
                  key={m}
                  x={0}
                  y={i * keyHeight}
                  width={totalSteps * stepWidth}
                  height={keyHeight}
                  fill={black ? "#0a0a0c" : "#0c0c0e"}
                />
              );
            })}
            {/* Vertical grid lines */}
            {Array.from({ length: totalSteps + 1 }).map((_, x) => {
              const isBeat = x % 4 === 0;
              const isBar = x % 16 === 0;
              return (
                <line
                  key={`v-${x}`}
                  x1={x * stepWidth}
                  y1={0}
                  x2={x * stepWidth}
                  y2={height}
                  stroke={isBar ? "#3F3F46" : isBeat ? "#27272A" : "#1A1A1D"}
                  strokeWidth={isBar ? 1.5 : 1}
                />
              );
            })}
            {/* Horizontal C lines */}
            {Array.from({ length: numKeys }).map((_, i) => {
              const m = maxMidi - i;
              if (m % 12 !== 0) return null;
              return (
                <line
                  key={`c-${m}`}
                  x1={0}
                  y1={i * keyHeight}
                  x2={totalSteps * stepWidth}
                  y2={i * keyHeight}
                  stroke="#27272A"
                  strokeDasharray="2,4"
                />
              );
            })}

            {/* Notes */}
            {allNotes.map((n) => {
              const x = n.start * stepWidth;
              const w = Math.max(4, n.duration * stepWidth - 1);
              const y = (maxMidi - n.midi) * keyHeight + 1;
              const h = keyHeight - 2;
              const color = LAYER_COLORS[n.layer];
              const noteKey = `${n.layer}-${n.midi}-${n.start}`;
              const isPlaying = playingNotes && playingNotes[n.layer] && playingNotes[n.layer].start === n.start && playingNotes[n.layer].midi === n.midi;
              return (
                <g
                  key={noteKey}
                  onMouseEnter={() => setHover({ ...n })}
                  onMouseLeave={() => setHover(null)}
                  data-testid={`note-${noteKey}`}
                >
                  <rect
                    x={x}
                    y={y}
                    width={w}
                    height={h}
                    fill={color}
                    fillOpacity={isPlaying ? 1 : 0.85}
                    stroke={isPlaying ? "#fff" : "rgba(255,255,255,0.25)"}
                    strokeWidth={isPlaying ? 1.5 : 0.5}
                    rx={2}
                  />
                  <rect x={x} y={y} width={2} height={h} fill="rgba(255,255,255,0.35)" />
                </g>
              );
            })}
          </g>
        </g>
      </svg>

      {hover && (
        <div className="absolute bottom-2 left-2 bg-black/70 backdrop-blur-md border border-white/10 px-3 py-1.5 font-mono-tech text-[11px] text-zinc-200 rounded-tactical">
          <span style={{ color: LAYER_COLORS[hover.layer] }}>● {LAYER_LABELS[hover.layer]}</span>
          <span className="ml-3 text-zinc-400">{midiToName(hover.midi)}</span>
          <span className="ml-3 text-zinc-500">start {hover.start.toFixed(2)} · dur {hover.duration.toFixed(2)} · vel {hover.velocity}</span>
        </div>
      )}
    </div>
  );
}
