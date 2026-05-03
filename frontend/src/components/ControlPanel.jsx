import React from "react";
import { Select, SelectContent, SelectItem, SelectTrigger, SelectValue } from "./ui/select";
import { Slider } from "./ui/slider";
import { Switch } from "./ui/switch";
import { Tabs, TabsList, TabsTrigger } from "./ui/tabs";
import { Sparkles, Wand2, Lock, Shuffle, AudioWaveform } from "lucide-react";
import { cn } from "../lib/utils";

const Section = ({ title, children, testid }) => (
  <div className="border-b border-zinc-800/70 pb-5 mb-5 last:border-b-0 last:mb-0 last:pb-0" data-testid={testid}>
    <div className="text-[10px] font-mono-tech tracking-[0.18em] text-zinc-500 mb-3 uppercase">{title}</div>
    <div className="space-y-3">{children}</div>
  </div>
);

const FieldLabel = ({ children }) => (
  <div className="text-xs text-zinc-400 font-medium">{children}</div>
);

export default function ControlPanel({
  options, params, setParams, onGenerate, generating
}) {
  if (!options) return null;
  const update = (k, v) => setParams({ ...params, [k]: v });

  const filteredKeys = options.keys;
  const genreObj = options.genres.find((g) => g.id === params.genre) || options.genres[0];
  const bpmMin = genreObj.bpm_range[0];
  const bpmMax = genreObj.bpm_range[1];

  return (
    <aside className="h-full overflow-y-auto p-5 bg-[#0c0c0e] border-r border-zinc-800/70" data-testid="control-panel">
      {/* Genre */}
      <Section title="Genre" testid="section-genre">
        <div className="grid grid-cols-2 gap-2">
          {options.genres.map((g) => (
            <button
              key={g.id}
              data-testid={`genre-${g.id}`}
              onClick={() => update("genre", g.id)}
              className={cn(
                "px-3 py-2.5 text-left border font-mono-tech text-xs uppercase tracking-wider btn-tactical rounded-tactical",
                params.genre === g.id
                  ? "bg-cyan-400/10 border-cyan-400 text-cyan-300"
                  : "bg-transparent border-zinc-800 text-zinc-300 hover:border-zinc-600"
              )}
            >
              <div className="font-bold">{g.id}</div>
              <div className="text-[9px] text-zinc-500 mt-0.5">{g.bpm_range[0]}–{g.bpm_range[1]} BPM</div>
            </button>
          ))}
        </div>
        <div className="text-[10px] text-zinc-600 italic font-mono-tech">{genreObj.description}</div>
      </Section>

      {/* BPM */}
      <Section title="Tempo" testid="section-bpm">
        <div className="flex items-center justify-between">
          <FieldLabel>BPM</FieldLabel>
          <span className="font-mono-tech text-cyan-300 text-base font-bold" data-testid="bpm-display">
            {params.bpm || genreObj.default_bpm}
          </span>
        </div>
        <Slider
          data-testid="bpm-slider"
          min={bpmMin}
          max={bpmMax}
          step={1}
          value={[params.bpm || genreObj.default_bpm]}
          onValueChange={(v) => update("bpm", v[0])}
        />
      </Section>

      {/* Key */}
      <Section title="Key & Mood" testid="section-key">
        <FieldLabel>Key Strategy</FieldLabel>
        <Tabs value={params.key_strategy} onValueChange={(v) => update("key_strategy", v)}>
          <TabsList className="grid grid-cols-3 w-full bg-zinc-900 h-8 p-0.5 rounded-tactical">
            <TabsTrigger value="specific" data-testid="key-strategy-specific" className="text-[10px] font-mono-tech uppercase">Specific</TabsTrigger>
            <TabsTrigger value="mood" data-testid="key-strategy-mood" className="text-[10px] font-mono-tech uppercase">By Mood</TabsTrigger>
            <TabsTrigger value="random" data-testid="key-strategy-random" className="text-[10px] font-mono-tech uppercase">Random</TabsTrigger>
          </TabsList>
        </Tabs>

        {params.key_strategy === "specific" && (
          <Select value={params.key_name || ""} onValueChange={(v) => update("key_name", v)}>
            <SelectTrigger data-testid="key-select" className="bg-zinc-900 border-zinc-800 font-mono-tech rounded-tactical">
              <SelectValue placeholder="Select key" />
            </SelectTrigger>
            <SelectContent>
              {filteredKeys.map((k) => (
                <SelectItem key={k.name} value={k.name} data-testid={`key-${k.name.replace(/\s/g, '-')}`} className="font-mono-tech">
                  <div>
                    <div className="font-bold">{k.name}</div>
                    <div className="text-[10px] text-zinc-500">{k.emotion}</div>
                  </div>
                </SelectItem>
              ))}
            </SelectContent>
          </Select>
        )}

        <FieldLabel>Mood</FieldLabel>
        <div className="grid grid-cols-3 gap-1.5">
          {options.moods.map((m) => (
            <button
              key={m}
              data-testid={`mood-${m}`}
              onClick={() => update("mood", m)}
              className={cn(
                "py-1.5 text-[10px] font-mono-tech uppercase tracking-wider border btn-tactical rounded-tactical",
                params.mood === m
                  ? "bg-cyan-400/10 border-cyan-400 text-cyan-300"
                  : "bg-transparent border-zinc-800 text-zinc-400 hover:border-zinc-600"
              )}
            >
              {m}
            </button>
          ))}
        </div>
      </Section>

      {/* Instrument */}
      <Section title="Instrument" testid="section-instrument">
        <FieldLabel>Type</FieldLabel>
        <Select value={params.instrument || ""} onValueChange={(v) => update("instrument", v)}>
          <SelectTrigger data-testid="instrument-select" className="bg-zinc-900 border-zinc-800 font-mono-tech rounded-tactical h-9">
            <SelectValue placeholder="Select instrument">
              {params.instrument
                ? (options.instruments.find((x) => x.id === params.instrument)?.label || params.instrument)
                : null}
            </SelectValue>
          </SelectTrigger>
          <SelectContent>
            {(genreObj.instruments || []).map((id) => {
              const ins = options.instruments.find((x) => x.id === id);
              if (!ins) return null;
              return (
                <SelectItem key={id} value={id} data-testid={`instrument-${id}`} className="font-mono-tech">
                  <div>
                    <div className="font-bold">{ins.label}</div>
                    <div className="text-[10px] text-zinc-500">{id.replace(/_/g, " ")}</div>
                  </div>
                </SelectItem>
              );
            })}
          </SelectContent>
        </Select>
        <div className="text-[10px] text-zinc-600 italic font-mono-tech">
          Genre-matched instruments only · drives chord sound + MIDI program
        </div>
      </Section>

      {/* Pattern */}
      <Section title="Pattern" testid="section-pattern">
        <FieldLabel>Bars</FieldLabel>
        <div className="grid grid-cols-2 gap-2">
          {options.bar_options.map((b) => (
            <button
              key={b}
              data-testid={`bars-${b}`}
              onClick={() => update("bars", b)}
              className={cn(
                "py-2 text-xs font-mono-tech border btn-tactical rounded-tactical",
                params.bars === b ? "bg-cyan-400/10 border-cyan-400 text-cyan-300" : "border-zinc-800 text-zinc-400 hover:border-zinc-600"
              )}
            >
              {b} BARS
            </button>
          ))}
        </div>

        <FieldLabel>Complexity</FieldLabel>
        <div className="grid grid-cols-3 gap-1.5">
          {options.complexities.map((c) => (
            <button
              key={c}
              data-testid={`complexity-${c}`}
              onClick={() => update("complexity", c)}
              className={cn(
                "py-1.5 text-[10px] font-mono-tech uppercase tracking-wider border btn-tactical rounded-tactical",
                params.complexity === c
                  ? "bg-cyan-400/10 border-cyan-400 text-cyan-300"
                  : "border-zinc-800 text-zinc-400 hover:border-zinc-600"
              )}
            >
              {c}
            </button>
          ))}
        </div>

        <div className="flex items-center justify-between pt-1">
          <div>
            <FieldLabel>7th Chords</FieldLabel>
            <div className="text-[9px] text-zinc-600 font-mono-tech uppercase">extended harmony</div>
          </div>
          <Switch
            data-testid="extended-harmony-switch"
            checked={params.extended_harmony}
            onCheckedChange={(v) => update("extended_harmony", v)}
          />
        </div>
        <div className="flex items-center justify-between">
          <div>
            <FieldLabel>Drums</FieldLabel>
            <div className="text-[9px] text-zinc-600 font-mono-tech uppercase">groove-matched kit</div>
          </div>
          <Switch
            data-testid="drums-switch"
            checked={params.drums_enabled}
            onCheckedChange={(v) => update("drums_enabled", v)}
          />
        </div>
      </Section>

      {/* Creativity Mode */}
      <Section title="AI Engine" testid="section-creativity">
        <div className="space-y-2">
          {[
            { id: "strict", label: "Strict", desc: "Rule-based, deterministic", icon: Lock },
            { id: "balanced", label: "Balanced", desc: "AI main melody + rules", icon: Wand2 },
            { id: "creative", label: "Creative", desc: "Full AI generation", icon: Sparkles },
          ].map(({ id, label, desc, icon: Icon }) => (
            <button
              key={id}
              data-testid={`mode-${id}`}
              onClick={() => update("creativity_mode", id)}
              className={cn(
                "w-full p-2.5 flex items-start gap-2 border text-left btn-tactical rounded-tactical",
                params.creativity_mode === id
                  ? "bg-cyan-400/10 border-cyan-400"
                  : "border-zinc-800 hover:border-zinc-600"
              )}
            >
              <Icon size={14} className={cn("mt-0.5", params.creativity_mode === id ? "text-cyan-300" : "text-zinc-500")} strokeWidth={1.5} />
              <div>
                <div className={cn("text-xs font-bold uppercase tracking-wider font-mono-tech", params.creativity_mode === id ? "text-cyan-300" : "text-zinc-300")}>
                  {label}
                </div>
                <div className="text-[10px] text-zinc-500">{desc}</div>
              </div>
            </button>
          ))}
        </div>
      </Section>

      {/* Groove */}
      <Section title="Groove" testid="section-groove">
        <div className="flex items-center justify-between">
          <FieldLabel>Humanize</FieldLabel>
          <Switch
            data-testid="humanize-switch"
            checked={params.humanize}
            onCheckedChange={(v) => update("humanize", v)}
          />
        </div>
        <div className="space-y-2">
          <div className="flex items-center justify-between">
            <FieldLabel>Swing</FieldLabel>
            <span className="font-mono-tech text-cyan-300 text-xs" data-testid="swing-display">{Math.round((params.swing || 0) * 100)}%</span>
          </div>
          <Slider
            data-testid="swing-slider"
            min={0}
            max={0.5}
            step={0.02}
            value={[params.swing || 0]}
            onValueChange={(v) => update("swing", v[0])}
          />
        </div>
      </Section>

      <button
        data-testid="generate-button"
        onClick={onGenerate}
        disabled={generating}
        className={cn(
          "w-full mt-2 py-3.5 font-mono-tech text-sm font-bold tracking-[0.15em] uppercase btn-tactical rounded-tactical",
          "bg-cyan-400 text-black hover:bg-cyan-300 disabled:opacity-60 disabled:cursor-not-allowed",
          "flex items-center justify-center gap-2 border border-cyan-300"
        )}
      >
        {generating ? (
          <>
            <span className="flex items-end gap-0.5 h-3">
              {[0, 1, 2, 3].map((i) => (
                <span
                  key={`eq-bar-${i}`}
                  className="eq-bar w-0.5 bg-black"
                  style={{ height: "100%", animationDelay: `${i * 0.12}s` }}
                />
              ))}
            </span>
            Generating...
          </>
        ) : (
          <>
            <AudioWaveform size={16} strokeWidth={1.8} />
            Generate Pattern
          </>
        )}
      </button>
    </aside>
  );
}
