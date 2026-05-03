import React from "react";
import { Select, SelectContent, SelectItem, SelectTrigger, SelectValue } from "./ui/select";
import { Switch } from "./ui/switch";
import { Tabs, TabsList, TabsTrigger } from "./ui/tabs";
import { Sparkles, Wand2, Lock, AudioWaveform } from "lucide-react";
import { cn } from "../lib/utils";
import { Section, FieldLabel, TacticalButton } from "./control/Primitives";
import GenreSection from "./control/GenreSection";
import TempoSection from "./control/TempoSection";
import GrooveSection from "./control/GrooveSection";

export default function ControlPanel({
  options, params, setParams, onGenerate, generating
}) {
  if (!options) return null;
  const update = (k, v) => setParams({ ...params, [k]: v });

  const genreObj = options.genres.find((g) => g.id === params.genre) || options.genres[0];

  return (
    <aside className="h-full overflow-y-auto p-5 bg-[#0c0c0e] border-r border-zinc-800/70" data-testid="control-panel">
      <GenreSection
        genres={options.genres}
        current={params.genre}
        onChange={(v) => update("genre", v)}
        currentGenreObj={genreObj}
      />

      <TempoSection
        bpm={params.bpm}
        min={genreObj.bpm_range[0]}
        max={genreObj.bpm_range[1]}
        defaultBpm={genreObj.default_bpm}
        onChange={(v) => update("bpm", v)}
      />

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
              {options.keys.map((k) => (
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
            <TacticalButton
              key={m}
              testid={`mood-${m}`}
              size="sm"
              active={params.mood === m}
              onClick={() => update("mood", m)}
            >
              {m}
            </TacticalButton>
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
            <TacticalButton
              key={b}
              testid={`bars-${b}`}
              active={params.bars === b}
              onClick={() => update("bars", b)}
            >
              {b} BARS
            </TacticalButton>
          ))}
        </div>

        <FieldLabel>Complexity</FieldLabel>
        <div className="grid grid-cols-3 gap-1.5">
          {options.complexities.map((c) => (
            <TacticalButton
              key={c}
              testid={`complexity-${c}`}
              size="sm"
              active={params.complexity === c}
              onClick={() => update("complexity", c)}
            >
              {c}
            </TacticalButton>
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

      <GrooveSection
        humanize={params.humanize}
        swing={params.swing}
        onChangeHumanize={(v) => update("humanize", v)}
        onChangeSwing={(v) => update("swing", v)}
      />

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
