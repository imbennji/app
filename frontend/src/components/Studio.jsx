import React, { useEffect, useState, useRef } from "react";
import ControlPanel from "./ControlPanel";
import PianoRoll from "./PianoRoll";
import Transport from "./Transport";
import ChordDisplay from "./ChordDisplay";
import SoundDesignPanel from "./SoundDesignPanel";
import HistorySheet from "./HistorySheet";
import { fetchOptions, generatePattern, midiDownloadUrl } from "../lib/api";
import { startPlayback, stopPlayback } from "../lib/audio";
import { toast } from "sonner";

const DEFAULT_PARAMS = {
  genre: "trap",
  key_strategy: "mood",
  key_name: "F# minor",
  mood: "dark",
  bars: 4,
  bpm: 140,
  complexity: "medium",
  humanize: true,
  swing: 0,
  creativity_mode: "balanced",
};

export default function Studio() {
  const [options, setOptions] = useState(null);
  const [params, setParams] = useState(DEFAULT_PARAMS);
  const [pattern, setPattern] = useState(null);
  const [generating, setGenerating] = useState(false);
  const [isPlaying, setIsPlaying] = useState(false);
  const [loop, setLoop] = useState(true);
  const [visibleLayers, setVisibleLayers] = useState(new Set(["chords", "main_melody", "counter_melody", "pad", "texture"]));
  const [historyOpen, setHistoryOpen] = useState(false);
  const [playingNotes, setPlayingNotes] = useState({});
  const playingTimers = useRef({});

  useEffect(() => {
    fetchOptions().then(setOptions).catch(() => toast.error("Failed to load options"));
    return () => stopPlayback();
  }, []);

  // When genre changes, snap BPM to default if outside range
  useEffect(() => {
    if (!options) return;
    const g = options.genres.find((x) => x.id === params.genre);
    if (g && (params.bpm < g.bpm_range[0] || params.bpm > g.bpm_range[1])) {
      setParams((p) => ({ ...p, bpm: g.default_bpm }));
    }
  }, [params.genre, options]); // eslint-disable-line react-hooks/exhaustive-deps

  const onGenerate = async () => {
    if (generating) return;
    setGenerating(true);
    stopPlayback();
    setIsPlaying(false);
    try {
      const payload = { ...params };
      if (params.key_strategy !== "specific") payload.key_name = null;
      const p = await generatePattern(payload);
      setPattern(p);
      toast.success(`Generated · ${p.key} · ${p.bpm} BPM`);
    } catch (e) {
      toast.error("Generation failed: " + (e?.response?.data?.detail || e.message));
    } finally {
      setGenerating(false);
    }
  };

  const onPlay = async () => {
    if (!pattern) return;
    try {
      await startPlayback(pattern, {
        loop,
        enabledLayers: Array.from(visibleLayers),
        onTick: (layer, note) => {
          setPlayingNotes((prev) => ({ ...prev, [layer]: note }));
          if (playingTimers.current[layer]) clearTimeout(playingTimers.current[layer]);
          playingTimers.current[layer] = setTimeout(() => {
            setPlayingNotes((prev) => {
              const next = { ...prev };
              delete next[layer];
              return next;
            });
          }, 250);
        },
      });
      setIsPlaying(true);
    } catch (e) {
      toast.error("Audio engine failed to start");
    }
  };

  const onStop = () => {
    stopPlayback();
    setIsPlaying(false);
    setPlayingNotes({});
  };

  const onDownload = () => {
    if (!pattern) return;
    const a = document.createElement("a");
    a.href = midiDownloadUrl(pattern.id);
    a.download = `${pattern.genre}_${pattern.key.replace(/\s/g, "_")}_${pattern.id.slice(0, 8)}.mid`;
    document.body.appendChild(a);
    a.click();
    a.remove();
    toast.success("MIDI downloaded");
  };

  const toggleLayer = (l) => {
    setVisibleLayers((prev) => {
      const next = new Set(prev);
      if (next.has(l)) next.delete(l);
      else next.add(l);
      return next;
    });
  };

  return (
    <div className="h-screen w-screen flex flex-col bg-[#09090B] text-zinc-100 overflow-hidden grain-overlay" data-testid="studio-root">
      <div className="flex flex-1 overflow-hidden">
        {/* Sidebar */}
        <div className="w-[320px] flex-shrink-0">
          <ControlPanel
            options={options}
            params={params}
            setParams={setParams}
            onGenerate={onGenerate}
            generating={generating}
          />
        </div>

        {/* Main stage */}
        <div className="flex-1 flex flex-col min-w-0">
          <Transport
            pattern={pattern}
            isPlaying={isPlaying}
            onPlay={onPlay}
            onStop={onStop}
            onDownload={onDownload}
            loop={loop}
            setLoop={setLoop}
            visibleLayers={visibleLayers}
            toggleLayer={toggleLayer}
            onOpenHistory={() => setHistoryOpen(true)}
          />
          <div className="flex-1 min-h-0 overflow-hidden p-3" data-testid="piano-roll-wrap">
            <PianoRoll pattern={pattern} visibleLayers={visibleLayers} playingNotes={playingNotes} />
          </div>
          <ChordDisplay pattern={pattern} />
          <SoundDesignPanel pattern={pattern} />
        </div>
      </div>

      <HistorySheet open={historyOpen} onOpenChange={setHistoryOpen} onLoad={(p) => { stopPlayback(); setIsPlaying(false); setPattern(p); }} />
    </div>
  );
}
