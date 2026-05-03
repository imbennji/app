import React, { useEffect, useState } from "react";
import { Link } from "react-router-dom";
import {
  ArrowLeft, BookOpenText, Drum, Music2, Piano, SlidersHorizontal,
  Sparkles, FileMusic, Lightbulb, Layers, KeyRound, Gauge, Workflow
} from "lucide-react";
import { cn } from "../lib/utils";

const SECTIONS = [
  { id: "intro", label: "Welcome", icon: BookOpenText },
  { id: "quickstart", label: "Quick Start", icon: Sparkles },
  { id: "controls", label: "Controls Reference", icon: SlidersHorizontal },
  { id: "genres", label: "Genres", icon: Music2 },
  { id: "drums", label: "Drum Stability System", icon: Drum },
  { id: "layers", label: "Layers", icon: Layers },
  { id: "ai-engine", label: "AI Engine", icon: Workflow },
  { id: "theory", label: "Music Theory Primer", icon: Piano },
  { id: "groove", label: "Groove & Humanize", icon: Gauge },
  { id: "key-mood", label: "Key & Mood", icon: KeyRound },
  { id: "export", label: "Export Workflow", icon: FileMusic },
  { id: "tips", label: "Tips & FAQ", icon: Lightbulb },
];

export default function Wiki() {
  const [active, setActive] = useState("intro");

  // Spy on scroll to highlight current section in sidebar.
  useEffect(() => {
    const handler = () => {
      const offsets = SECTIONS.map((s) => {
        const el = document.getElementById(s.id);
        if (!el) return { id: s.id, top: Infinity };
        return { id: s.id, top: Math.abs(el.getBoundingClientRect().top - 120) };
      });
      offsets.sort((a, b) => a.top - b.top);
      if (offsets[0]) setActive(offsets[0].id);
    };
    const main = document.getElementById("wiki-scroll");
    main?.addEventListener("scroll", handler, { passive: true });
    handler();
    return () => main?.removeEventListener("scroll", handler);
    // eslint-disable-next-line react-hooks/exhaustive-deps -- mount-only; SECTIONS is module-level constant, setActive is stable
  }, []);

  const scrollTo = (id) => {
    const el = document.getElementById(id);
    if (el) el.scrollIntoView({ behavior: "smooth", block: "start" });
  };

  return (
    <div className="h-screen w-screen flex flex-col bg-[#09090B] text-zinc-100 overflow-hidden grain-overlay" data-testid="wiki-root">
      <WikiHeader />
      <div className="flex flex-1 min-h-0 overflow-hidden">
        <WikiSidebar active={active} onSelect={scrollTo} />
        <main
          id="wiki-scroll"
          className="flex-1 overflow-y-auto px-10 py-12 max-w-none"
          data-testid="wiki-main"
        >
          <div className="max-w-3xl mx-auto space-y-20 pb-32">
            <Intro />
            <QuickStart />
            <Controls />
            <Genres />
            <DrumSystem />
            <Layers_ />
            <AIEngine />
            <Theory />
            <Groove />
            <KeyMood />
            <Export />
            <Tips />
          </div>
        </main>
      </div>
    </div>
  );
}

const WikiHeader = () => (
  <header className="border-b border-zinc-800/70 bg-[#0c0c0e] px-6 py-3 flex items-center gap-4" data-testid="wiki-header">
    <div className="flex items-center gap-2">
      <div className="w-7 h-7 bg-cyan-400 flex items-center justify-center rounded-tactical">
        <span className="font-display font-black text-black text-sm">M</span>
      </div>
      <div>
        <div className="font-display font-black tracking-tight text-zinc-100 text-base leading-none">MIDIFORGE</div>
        <div className="font-mono-tech text-[9px] text-zinc-500 uppercase tracking-wider">wiki · v1</div>
      </div>
    </div>
    <div className="flex-1" />
    <Link
      to="/"
      data-testid="wiki-back-to-studio"
      className="px-3 h-9 flex items-center gap-2 border border-zinc-800 hover:border-cyan-400 hover:text-cyan-300 text-zinc-300 font-mono-tech text-xs uppercase tracking-wider rounded-tactical btn-tactical"
    >
      <ArrowLeft size={13} strokeWidth={1.5} />
      Back to Studio
    </Link>
  </header>
);

const WikiSidebar = ({ active, onSelect }) => (
  <aside className="w-[260px] flex-shrink-0 border-r border-zinc-800/70 bg-[#0c0c0e] overflow-y-auto py-6 px-3" data-testid="wiki-sidebar">
    <div className="text-[10px] font-mono-tech tracking-[0.18em] text-zinc-500 px-3 mb-3 uppercase">
      Documentation
    </div>
    <nav className="space-y-0.5">
      {SECTIONS.map(({ id, label, icon: Icon }) => (
        <button
          key={id}
          onClick={() => onSelect(id)}
          data-testid={`wiki-nav-${id}`}
          className={cn(
            "w-full flex items-center gap-2.5 px-3 py-2 text-left rounded-tactical font-mono-tech text-[11px] uppercase tracking-wider btn-tactical",
            active === id
              ? "bg-cyan-400/10 text-cyan-300 border border-cyan-400/40"
              : "text-zinc-400 hover:text-zinc-200 border border-transparent"
          )}
        >
          <Icon size={13} strokeWidth={1.5} />
          {label}
        </button>
      ))}
    </nav>
  </aside>
);

// ─── Section primitives ───────────────────────────────────────────────────────

const H2 = ({ children, id }) => (
  <h2 id={id} className="scroll-mt-8 font-display text-3xl sm:text-4xl text-zinc-50 tracking-tight border-b border-zinc-800 pb-3 mb-6">
    {children}
  </h2>
);
const H3 = ({ children }) => (
  <h3 className="font-display text-xl text-cyan-300 mt-8 mb-3 tracking-tight">{children}</h3>
);
const P = ({ children }) => (
  <p className="text-zinc-300 leading-relaxed mb-4 text-[15px]">{children}</p>
);
const Code = ({ children }) => (
  <code className="font-mono-tech text-cyan-300 bg-zinc-900/80 border border-zinc-800 px-1.5 py-0.5 rounded text-[12.5px]">
    {children}
  </code>
);
const Callout = ({ tone = "info", children }) => {
  const map = {
    info: "border-cyan-400/30 bg-cyan-400/5 text-cyan-100",
    warn: "border-amber-400/30 bg-amber-400/5 text-amber-100",
    note: "border-zinc-700 bg-zinc-900/60 text-zinc-300",
  };
  return (
    <div className={cn("border-l-2 pl-4 py-3 my-5 text-[14px] rounded-r", map[tone])}>
      {children}
    </div>
  );
};
const Pill = ({ children, accent }) => (
  <span className={cn(
    "inline-block px-2 py-0.5 font-mono-tech text-[10px] uppercase tracking-wider rounded-tactical border",
    accent ? "border-cyan-400 text-cyan-300 bg-cyan-400/5" : "border-zinc-700 text-zinc-400"
  )}>
    {children}
  </span>
);
const Table = ({ headers, rows }) => (
  <div className="overflow-x-auto my-5 border border-zinc-800 rounded-tactical">
    <table className="w-full text-[13px]">
      <thead className="bg-zinc-900/60">
        <tr>
          {headers.map((h) => (
            <th key={h} className="text-left font-mono-tech text-[10px] uppercase tracking-wider text-zinc-400 px-3 py-2 border-b border-zinc-800">
              {h}
            </th>
          ))}
        </tr>
      </thead>
      <tbody>
        {rows.map((r) => {
          const rowKey = r.map((c) => (typeof c === "string" ? c : "_")).join("|");
          return (
            <tr key={rowKey} className="border-b border-zinc-800/60 last:border-b-0 hover:bg-zinc-900/30">
              {r.map((c, j) => (
                <td key={`${rowKey}-${headers[j]}`} className="px-3 py-2 text-zinc-300 font-mono-tech text-[12.5px] align-top">
                  {c}
                </td>
              ))}
            </tr>
          );
        })}
      </tbody>
    </table>
  </div>
);

// ─── Sections ─────────────────────────────────────────────────────────────────

const Intro = () => (
  <section data-testid="wiki-section-intro">
    <H2 id="intro">Welcome to MIDIFORGE</H2>
    <P>
      MIDIFORGE is a hybrid melody &amp; chord-progression generator built for modern
      producers. It pairs a deterministic music-theory engine (scales, chords, drum
      patterns, BPM rules) with optional AI layers for melody and sound-design
      suggestions — so what you hear sounds like a song, not a random scale-runner.
    </P>
    <P>
      Use it to spark sessions, lock in a groove, audition a key change, or grab a
      pre-laid-out MIDI you can drag straight into your DAW.
    </P>
    <div className="grid sm:grid-cols-3 gap-3 mt-6">
      <Card title="Hybrid engine" desc="Rule-based theory + AI melody for musical-feeling output." />
      <Card title="Stability-first drums" desc="Locked groove patterns, controlled variation. No chaos." />
      <Card title="DAW-ready MIDI" desc="Combined .mid or per-layer .zip export." />
    </div>
  </section>
);

const Card = ({ title, desc }) => (
  <div className="border border-zinc-800 rounded-tactical p-4 bg-zinc-950/30">
    <div className="font-mono-tech text-[11px] uppercase tracking-wider text-cyan-300 mb-1.5">{title}</div>
    <div className="text-zinc-400 text-[13px] leading-relaxed">{desc}</div>
  </div>
);

const QuickStart = () => (
  <section data-testid="wiki-section-quickstart">
    <H2 id="quickstart">Quick Start</H2>
    <P>Five clicks and you have a usable loop. Here's the minimum path.</P>
    <ol className="list-decimal list-inside space-y-3 text-zinc-300 text-[15px]">
      <li>Pick a <Code>genre</Code> in the left panel — the BPM range and instrument list adjust automatically.</li>
      <li>Choose <Code>Key Strategy</Code>: <Pill>By Mood</Pill> is the easiest start.</li>
      <li>Pick a <Code>mood</Code> (sad, dark, happy, love, ambient, aggressive). The engine narrows keys to ones that emotionally fit.</li>
      <li>Set <Code>bars</Code> (4 is the sweet spot for loops; 8 for longer phrases) and pick a <Code>complexity</Code>.</li>
      <li>Press <Pill accent>Generate Pattern</Pill>. Hit play. Drag the <Code>.mid</Code> into your DAW.</li>
    </ol>
    <Callout tone="info">
      <strong>Tip:</strong> The <Code>Remix</Code> arrow next to each layer in the
      transport bar regenerates only that layer, keeping the rest intact. Great for
      iterating on a melody without losing the chord progression.
    </Callout>
  </section>
);

const Controls = () => (
  <section data-testid="wiki-section-controls">
    <H2 id="controls">Controls Reference</H2>
    <P>Every control in the left panel, in order, with what it actually does.</P>

    <H3>Genre</H3>
    <P>
      Pick from <Pill>Trap</Pill> <Pill>Hiphop</Pill> <Pill>Pop</Pill> <Pill>House</Pill> <Pill>Techno</Pill>.
      Genre drives BPM range, chord rhythm, drum kit, instrument shortlist, and melodic density.
      Switching genre auto-resets BPM and instrument to that genre's defaults.
    </P>

    <H3>Tempo</H3>
    <P>
      The slider's min/max are clamped to the active genre's BPM range (e.g. Trap 130-170,
      House 120-130). Output MIDI is rendered at this tempo, and audio playback follows it.
    </P>

    <H3>Key &amp; Mood</H3>
    <P>
      <Code>Specific</Code> lets you pick a key directly. <Code>By Mood</Code> picks
      a key whose emotional palette matches your mood. <Code>Random</Code> shuffles within
      all 13 supported keys. See the <a href="#key-mood" className="text-cyan-300 underline-offset-2 hover:underline">Key &amp; Mood</a> section for the full table.
    </P>

    <H3>Instrument</H3>
    <P>
      Drives the chord-instrument tone for both audio playback (Tone.js) and MIDI program
      change (so the right patch loads in your DAW). Choices are filtered to instruments
      idiomatic to the genre.
    </P>

    <H3>Pattern · Bars</H3>
    <P>
      4 bars = a tight loop. 8 bars = a phrase with progression. The drum engine treats
      bars 1-2 as <Pill>stable</Pill>, bar 3 as <Pill>variation</Pill>, bar 4 as <Pill>fill</Pill>,
      and repeats this cycle for 8-bar mode.
    </P>

    <H3>Pattern · Complexity</H3>
    <P>
      Maps directly to the drum <strong>variation budget</strong> as well as melodic
      density.
    </P>
    <Table
      headers={["Setting", "Drum variation", "Melody"]}
      rows={[
        ["simple",  "10%", "Sparser rhythm grid, fewer accents"],
        ["medium",  "18%", "Standard rhythm grid"],
        ["complex", "25%", "Adds 16th-note accents, more zone kicks/rolls"],
      ]}
    />

    <H3>7th Chords (Extended Harmony)</H3>
    <P>
      Upgrades the 4-chord progression from triads to 7th chords (e.g. <Code>Cmaj7</Code>,
      <Code> Am7</Code>, <Code>G7</Code>). Adds richness and a more jazzy/r&amp;b colour.
    </P>

    <H3>Drums</H3>
    <P>
      Toggles the drum layer on/off. Patterns are genre-locked; see <a href="#drums" className="text-cyan-300 underline-offset-2 hover:underline">Drum Stability System</a>.
    </P>

    <H3>AI Engine</H3>
    <P>
      <Code>Strict</Code> = pure rules. <Code>Balanced</Code> = AI generates the main
      melody, rules handle everything else. <Code>Creative</Code> = AI on both main
      and counter melody. See <a href="#ai-engine" className="text-cyan-300 underline-offset-2 hover:underline">AI Engine</a>.
    </P>

    <H3>Groove · Humanize</H3>
    <P>
      Adds tiny timing offsets (±60 µ-bar) and ±8 velocity jitter to non-drum layers,
      giving the loop a played-by-hand feel.
    </P>

    <H3>Groove · Swing</H3>
    <P>
      Pushes off-beat 1/16ths later by 0-50%. Subtle for trap, classic for shuffle/hiphop,
      essential for swung house.
    </P>
  </section>
);

const Genres = () => (
  <section data-testid="wiki-section-genres">
    <H2 id="genres">Genres</H2>
    <P>Every genre has its own BPM zone, chord rhythm, drum kit, and recommended instruments.</P>
    <Table
      headers={["Genre", "BPM", "Chord rhythm", "Drum feel", "Idiomatic instruments"]}
      rows={[
        ["Trap",   "130-170 (140)", "Long sustains",      "Beat-1 kick + b3 snare + 1/8 hats, 808 sub", "Rhodes, EP, Piano, Clean Gtr"],
        ["Hiphop", "70-100 (88)",   "Long sustains",      "b1 kick + b2/b4 snare + swung hats, 808 sub", "Rhodes, Piano, EP, Acoustic Gtr"],
        ["Pop",    "90-130 (110)",  "Half-bar hits",      "b1/b3 kick + b2/b4 snare + 1/8 hats",         "Piano, EP, Clean/Acoustic Gtr"],
        ["House",  "120-130 (124)", "4× 1/4 stabs",       "4-on-floor + clap + offbeat hats, open hats", "Rhodes, EP, Piano"],
        ["Techno", "120-150 (128)", "4× 1/4 stabs",       "4-on-floor + 1/16 hat hypnosis",              "EP, Rhodes, Piano"],
      ]}
    />
    <Callout tone="note">
      The chord rhythm has 4 micro-variations per bar (stable / stable / stable / lift),
      so 4-bar loops never feel mechanically identical.
    </Callout>
  </section>
);

const DrumSystem = () => (
  <section data-testid="wiki-section-drums">
    <H2 id="drums">Drum Stability System</H2>
    <P>
      MIDIFORGE drums prioritise <strong>groove and stability over randomness</strong>.
      Each genre has a fixed base pattern that <em>cannot</em> be regenerated away;
      variation only modifies <em>around</em> that pattern.
    </P>

    <H3>Bar structure (every 4 bars)</H3>
    <Table
      headers={["Bars", "Role", "What changes"]}
      rows={[
        ["1-2", "stable",    "Locked base pattern only — no zone kicks, no rolls."],
        ["3",   "variation", "Light zone kicks, perc fills."],
        ["4",   "fill",      "Maximum allowed: extra kicks, hat rolls, perc, 808 split."],
      ]}
    />

    <H3>Variation budget</H3>
    <P>
      The <Code>complexity</Code> control sets the maximum % of notes that may vary
      per generation:
    </P>
    <Table
      headers={["Complexity", "Variation %"]}
      rows={[["simple", "10%"], ["medium", "18%"], ["complex", "25%"]]}
    />

    <H3>Kick rules</H3>
    <ul className="list-disc list-inside text-zinc-300 space-y-1.5 text-[14px] mb-4">
      <li>Min spacing: <Code>1/8</Code> note (no rapid double-kicks).</li>
      <li>Max kicks/bar — Trap 3-5 · Hiphop 2-4 · Pop 2-3 · House/Techno fixed at 4.</li>
      <li>Optional kicks come from <strong>groove zones</strong>, not random placement.</li>
    </ul>
    <Callout tone="info">
      <strong>Trap kick zones</strong>: beat 1 (locked) · before snare (2.5-2.75) · after snare (3.25-3.75).
      Kicks only appear inside these zones — the groove is structurally syncopated, not chaotically scattered.
    </Callout>

    <H3>Snare / clap rules</H3>
    <ul className="list-disc list-inside text-zinc-300 space-y-1.5 text-[14px] mb-4">
      <li>Trap: snare on <strong>beat 3 only</strong>.</li>
      <li>Hiphop / Pop / House / Techno: snare (or clap) on <strong>beats 2 &amp; 4</strong>.</li>
      <li><strong>Never</strong> double-hits on locked snare positions.</li>
      <li>Ghost notes: low velocity (&lt;40% of 127), placed off main beats only.</li>
    </ul>

    <H3>Hi-hat rules</H3>
    <Table
      headers={["Genre", "Base pattern", "Rolls / bar (fill only)"]}
      rows={[
        ["Trap",   "1/8",       "0-2"],
        ["Hiphop", "1/8 (swungable)", "0-1"],
        ["Pop",    "1/8",       "0-1"],
        ["House",  "Offbeat (2,6,10,14)", "—"],
        ["Techno", "1/16",      "—"],
      ]}
    />
    <P>
      Rolls have a <strong>max length of 1 beat</strong> (4 sixteenths) and never
      overlap. They only appear on fill bars (bar 4, 8, …).
    </P>

    <H3>What is <em>not</em> allowed</H3>
    <ul className="list-disc list-inside text-zinc-300 space-y-1 text-[14px] mb-4">
      <li>Rewriting the whole pattern between bars.</li>
      <li>Random off-grid kicks that break the groove.</li>
      <li>Overlapping hat rolls.</li>
      <li>Snare doubles on beat 2/4 (or beat 3 in trap).</li>
    </ul>
    <Callout tone="info">
      The <strong>goal</strong>: drum patterns that feel tight, professional, and
      repeatable — not random or chaotic.
    </Callout>
  </section>
);

const Layers_ = () => (
  <section data-testid="wiki-section-layers">
    <H2 id="layers">Layers</H2>
    <P>Six layers per pattern. Each is independently toggleable, remixable, and exported as its own .mid in zip mode.</P>
    <Table
      headers={["Layer", "What it is", "Range"]}
      rows={[
        ["Chords",         "The 4-chord progression with genre-specific rhythm.", "Mid"],
        ["Main melody",    "Lead line. AI in Balanced/Creative, rule-based in Strict.", "Top"],
        ["Counter melody", "Answering phrase, fills gaps. AI only in Creative.", "Mid-top"],
        ["Pad",            "Sustained chords one octave below — atmosphere glue.", "Low-mid"],
        ["Texture",        "Fast 1/8 arp two octaves up — granular movement.", "Top"],
        ["Drums",          "Genre-locked kit (kick, snare/clap, hats, perc, 808).", "Rhythmic"],
      ]}
    />
  </section>
);

const AIEngine = () => (
  <section data-testid="wiki-section-ai-engine">
    <H2 id="ai-engine">AI Engine</H2>
    <P>Three modes that trade determinism for creativity.</P>
    <Table
      headers={["Mode", "Main melody", "Counter melody", "Best for"]}
      rows={[
        ["Strict",   "Rule-based",      "Rule-based",  "Reproducible, theory-correct sketches"],
        ["Balanced", "AI",              "Rule-based",  "Default — interesting top-line, stable rest"],
        ["Creative", "AI",              "AI",          "Maximum surprise and color"],
      ]}
    />
    <Callout tone="note">
      AI calls are gated by your Emergent LLM key budget. If a call fails, MIDIFORGE
      transparently falls back to the rule-based generator — you'll always get a pattern.
    </Callout>
  </section>
);

const Theory = () => (
  <section data-testid="wiki-section-theory">
    <H2 id="theory">Music Theory Primer</H2>
    <P>You don't <em>need</em> theory to use MIDIFORGE — but here's the cheat-sheet behind the controls.</P>

    <H3>Scales</H3>
    <P>
      MIDIFORGE uses two scale types: <strong>major</strong> (bright, resolved) and
      <strong> natural minor</strong> (darker, melancholic). Every key in the picker is one of these.
    </P>

    <H3>Roman numerals &amp; chord qualities</H3>
    <P>
      Each chord in the progression is described by a Roman numeral. Uppercase = major,
      lowercase = minor, <Code>°</Code> = diminished. A progression like <Code>i - VI - III - VII</Code>{" "}
      reads as: minor tonic, sixth, third, seventh — the canonical "epic minor" shape.
    </P>

    <H3>Voice leading</H3>
    <P>
      The engine automatically applies inversions to keep adjacent chords close together
      in pitch space, so transitions sound smooth (no big leaps between root positions).
    </P>

    <H3>7th chords</H3>
    <P>
      Toggle <Pill>7th Chords</Pill> to upgrade triads. <Code>maj</Code> → <Code>maj7</Code>{" "}
      adds the major 7th (dreamy), <Code>min</Code> → <Code>min7</Code> adds the minor 7th
      (smooth, neo-soul), <Code>V</Code> → <Code>V7</Code> creates strong dominant tension
      that wants to resolve.
    </P>
  </section>
);

const Groove = () => (
  <section data-testid="wiki-section-groove">
    <H2 id="groove">Groove &amp; Humanize</H2>
    <H3>Humanize</H3>
    <P>
      Slightly randomises start times and velocities of melody/chord/pad notes so the
      loop doesn't feel quantised to a grid. Drums are intentionally <strong>not</strong>{" "}
      humanised — they need to sit tight.
    </P>
    <H3>Swing</H3>
    <P>
      Off-beat 1/16ths get pushed later by <Code>swing × 1/16</Code>. 0% = straight,
      ~16% = light shuffle, 33% = triplet feel, 50% = full triplet swing. Try ~12-16%
      on hiphop / lo-fi for that Dilla bounce.
    </P>
  </section>
);

const KeyMood = () => (
  <section data-testid="wiki-section-key-mood">
    <H2 id="key-mood">Key &amp; Mood</H2>
    <P>13 keys, each tagged with the moods it naturally fits.</P>
    <Table
      headers={["Key", "Emotion", "Best moods"]}
      rows={[
        ["F# minor", "dark, emotional, introspective", "dark, sad, ambient"],
        ["D minor",  "sad, dramatic",                 "sad, dark, love"],
        ["A minor",  "neutral sad, melodic",          "sad, ambient, love"],
        ["C# minor", "emotional, modern, ambient",    "ambient, sad, dark, love"],
        ["G minor",  "dark, aggressive",              "dark, aggressive"],
        ["E minor",  "nostalgic, emotional",          "sad, ambient, love"],
        ["B minor",  "deep, moody",                   "dark, sad"],
        ["C major",  "happy, simple, clean",          "happy"],
        ["G major",  "bright, uplifting",             "happy"],
        ["D major",  "energetic, positive",           "happy, aggressive"],
        ["A major",  "emotional but hopeful",         "happy, ambient, love"],
        ["F major",  "warm, soft, romantic",          "ambient, happy, love"],
        ["E major",  "bright, modern",                "happy, love"],
      ]}
    />
  </section>
);

const Export = () => (
  <section data-testid="wiki-section-export">
    <H2 id="export">Export Workflow</H2>
    <P>The transport bar's <Pill accent>Download</Pill> button gives you two options.</P>
    <H3>Combined .mid</H3>
    <P>
      One MIDI file with all layers on separate tracks. Perfect for DAWs that drag-and-drop
      multi-track MIDI cleanly (FL Studio, Cubase). Each track has the right GM patch set so
      your DAW loads sensible default sounds.
    </P>
    <H3>Per-layer .zip</H3>
    <P>
      A zip with one .mid per layer (chords.mid, main_melody.mid, …). Better for Ableton
      Live and Logic, which prefer dropping individual MIDI clips onto separate tracks.
    </P>
    <H3>Share link</H3>
    <P>
      The <Pill>Share</Pill> button copies a URL with the pattern ID. Anyone visiting it
      loads the exact same pattern — handy for collab and feedback.
    </P>
  </section>
);

const Tips = () => (
  <section data-testid="wiki-section-tips">
    <H2 id="tips">Tips &amp; FAQ</H2>

    <H3>"My loop sounds samey across bars"</H3>
    <P>
      Crank <Code>complexity</Code> to <Code>complex</Code> (25% variation) and switch
      to 8 bars — fills land on bars 4 and 8 for a longer phrase.
    </P>

    <H3>"The melody drifts off the chords"</H3>
    <P>
      Try <Code>Strict</Code> mode. It's deterministic and chord-tone-locked. Then switch
      back to <Code>Balanced</Code> once you've found a key/genre you like.
    </P>

    <H3>"Drums are too busy"</H3>
    <P>
      Drop complexity to <Code>simple</Code> (10% variation) — fills become very subtle.
      Or disable the <Code>Drums</Code> toggle entirely and lay down your own kit.
    </P>

    <H3>"How do I keep the chords but try a new melody?"</H3>
    <P>
      Click the small <Pill>↻</Pill> (Remix) icon next to <Code>Main Melody</Code> in the
      transport bar. Only that layer regenerates.
    </P>

    <H3>"Where does the pattern ID come from?"</H3>
    <P>
      Every generation creates a UUID and is persisted server-side. The <Code>?id=…</Code>{" "}
      URL parameter loads any pattern you have the ID for — including ones shared with you.
    </P>

    <Callout tone="note">
      Found a bug or have a feature idea? The whole engine is open and modular — drum
      rules live in <Code>backend/data.py</Code> under <Code>GENRE_DRUM_RULES</Code>,
      progressions live in <Code>PROGRESSIONS_MAJOR / PROGRESSIONS_MINOR</Code>.
    </Callout>
  </section>
);
