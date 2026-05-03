import React, { useEffect, useState, useRef } from "react";
import ControlPanel from "./ControlPanel";
import PianoRoll from "./PianoRoll";
import Transport from "./Transport";
import ChordDisplay from "./ChordDisplay";
import SoundDesignPanel from "./SoundDesignPanel";
import HistorySheet from "./HistorySheet";
import DrumSoundDesign from "./DrumSoundDesign";
import { fetchOptions, generatePattern, fetchPattern, midiDownloadUrl, midiZipDownloadUrl, remixLayer } from "../lib/api";
import { startPlayback, stopPlayback } from "../lib/audio";
import { toast } from "sonner";

const ALL_LAYERS = ["chords", "main_melody", "counter_melody", "pad", "texture", "drums"];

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
  extended_harmony: false,
  drums_enabled: true,
  instrument: null,
};

function getQueryId() {
  if (typeof window === "undefined") return null;
  const u = new URL(window.location.href);
  return u.searchParams.get("id");
}

function setQueryId(id) {
  if (typeof window === "undefined") return;
  const u = new URL(window.location.href);
  if (id) u.searchParams.set("id", id);
  else u.searchParams.delete("id");
  window.history.replaceState({}, "", u.toString());
}

export default function Studio() {
  const [options, setOptions] = useState(null);
  const [params, setParams] = useState(DEFAULT_PARAMS);
  const [pattern, setPattern] = useState(null);
  const [generating, setGenerating] = useState(false);
  const [isPlaying, setIsPlaying] = useState(false);
  const [loop, setLoop] = useState(true);
  const [visibleLayers, setVisibleLayers] = useState(new Set(ALL_LAYERS));
  const [historyOpen, setHistoryOpen] = useState(false);
  const [playingNotes, setPlayingNotes] = useState({});
  const [remixing, setRemixing] = useState(null);
  const playingTimers = useRef({});

  useEffect(() => {
    fetchOptions().then(setOptions).catch(() => toast.error("Failed to load options"));
    // Load pattern from ?id= if present
    const qid = getQueryId();
    if (qid) {
      fetchPattern(qid)
        .then((p) => { setPattern(p); toast.success(`Loaded shared pattern · ${p.key}`); })
        .catch(() => { toast.error("Shared pattern not found"); setQueryId(null); });
    }
    return () => stopPlayback();
    // eslint-disable-next-line react-hooks/exhaustive-deps -- mount-only effect; setters & module fns are stable
  }, []);

  const prevGenreRef = useRef(null);

  useEffect(() => {
    if (!options) return;
    const g = options.genres.find((x) => x.id === params.genre);
    if (!g) return;
    const updates = {};
    if (params.bpm < g.bpm_range[0] || params.bpm > g.bpm_range[1]) {
      updates.bpm = g.default_bpm;
    }
    const allowed = g.instruments || [];
    // Reset instrument to genre default whenever the genre actually changes,
    // OR if current instrument is not allowed for this genre.
    const genreChanged = prevGenreRef.current !== null && prevGenreRef.current !== params.genre;
    if (genreChanged || !params.instrument || !allowed.includes(params.instrument)) {
      updates.instrument = allowed[0] || null;
    }
    prevGenreRef.current = params.genre;
    if (Object.keys(updates).length) {
      setParams((p) => ({ ...p, ...updates }));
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
      setQueryId(p.id);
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

  const onDownloadZip = () => {
    if (!pattern) return;
    const a = document.createElement("a");
    a.href = midiZipDownloadUrl(pattern.id);
    a.download = `${pattern.genre}_${pattern.key.replace(/\s/g, "_")}_${pattern.id.slice(0, 8)}_per-layer.zip`;
    document.body.appendChild(a);
    a.click();
    a.remove();
    toast.success("Per-layer .zip downloaded");
  };

  const onShare = async () => {
    if (!pattern) return;
    const u = new URL(window.location.href);
    u.searchParams.set("id", pattern.id);
    const url = u.toString();
    try {
      await navigator.clipboard.writeText(url);
      toast.success("Share link copied to clipboard");
    } catch (e) {
      toast.error("Could not copy link — copy from the URL bar");
    }
  };

  const onRemix = async (layer) => {
    if (!pattern || remixing) return;
    setRemixing(layer);
    stopPlayback();
    setIsPlaying(false);
    try {
      const p = await remixLayer(pattern.id, layer);
      setPattern(p);
      setQueryId(p.id);
      toast.success(`Remixed · ${layer.replace("_", " ")}`);
    } catch (e) {
      toast.error("Remix failed: " + (e?.response?.data?.detail || e.message));
    } finally {
      setRemixing(null);
    }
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
        <div className="w-[320px] flex-shrink-0">
          <ControlPanel
            options={options}
            params={params}
            setParams={setParams}
            onGenerate={onGenerate}
            generating={generating}
          />
        </div>

        <div className="flex-1 flex flex-col min-w-0">
          <Transport
            pattern={pattern}
            isPlaying={isPlaying}
            onPlay={onPlay}
            onStop={onStop}
            onDownload={onDownload}
            onDownloadZip={onDownloadZip}
            onShare={onShare}
            loop={loop}
            setLoop={setLoop}
            visibleLayers={visibleLayers}
            toggleLayer={toggleLayer}
            onOpenHistory={() => setHistoryOpen(true)}
            onRemix={onRemix}
            remixing={remixing}
          />
          <div className="flex-1 min-h-0 overflow-hidden p-3" data-testid="piano-roll-wrap">
            <PianoRoll pattern={pattern} visibleLayers={visibleLayers} playingNotes={playingNotes} />
          </div>
          <ChordDisplay pattern={pattern} />
          <SoundDesignPanel pattern={pattern} />
          <DrumSoundDesign pattern={pattern} />
        </div>
      </div>

      <HistorySheet
        open={historyOpen}
        onOpenChange={setHistoryOpen}
        onLoad={(p) => { stopPlayback(); setIsPlaying(false); setPattern(p); setQueryId(p.id); }}
      />
    </div>
  );
}
