import React, { useEffect, useState } from "react";
import { Sheet, SheetContent, SheetHeader, SheetTitle, SheetDescription } from "./ui/sheet";
import { fetchHistory, fetchPattern, deletePattern } from "../lib/api";
import { Trash2, Music } from "lucide-react";
import { toast } from "sonner";

export default function HistorySheet({ open, onOpenChange, onLoad }) {
  const [items, setItems] = useState([]);
  const [loading, setLoading] = useState(false);

  useEffect(() => {
    if (!open) return;
    let alive = true;
    setLoading(true);
    fetchHistory().then((d) => { if (alive) { setItems(d); setLoading(false); } })
      .catch(() => { if (alive) setLoading(false); });
    return () => { alive = false; };
    // eslint-disable-next-line react-hooks/exhaustive-deps -- only re-run when sheet opens
  }, [open]);

  const handleLoad = async (id) => {
    try {
      const p = await fetchPattern(id);
      onLoad(p);
      onOpenChange(false);
      toast.success("Pattern loaded");
    } catch (e) {
      toast.error("Failed to load pattern");
    }
  };

  const handleDelete = async (e, id) => {
    e.stopPropagation();
    try {
      await deletePattern(id);
      setItems(items.filter((i) => i.id !== id));
      toast.success("Deleted");
    } catch (err) {
      toast.error("Delete failed");
    }
  };

  return (
    <Sheet open={open} onOpenChange={onOpenChange}>
      <SheetContent side="right" className="bg-[#0c0c0e] border-l border-zinc-800 w-full sm:max-w-md overflow-y-auto" data-testid="history-sheet">
        <SheetHeader className="border-b border-zinc-800 pb-3 mb-4">
          <SheetTitle className="font-display font-black text-zinc-100 tracking-tight uppercase">
            History
          </SheetTitle>
          <SheetDescription className="font-mono-tech text-[10px] text-zinc-500 uppercase tracking-wider">
            Recent generations
          </SheetDescription>
        </SheetHeader>

        {loading && (
          <div className="text-zinc-500 text-sm font-mono-tech">Loading…</div>
        )}

        {!loading && items.length === 0 && (
          <div className="text-center py-12">
            <Music size={32} strokeWidth={1} className="mx-auto text-zinc-700 mb-2" />
            <div className="font-mono-tech text-[11px] text-zinc-500 uppercase tracking-wider">
              No patterns yet
            </div>
          </div>
        )}

        <div className="space-y-2">
          {items.map((p) => (
            <div
              key={p.id}
              data-testid={`history-item-${p.id}`}
              role="button"
              tabIndex={0}
              onClick={() => handleLoad(p.id)}
              onKeyDown={(e) => { if (e.key === "Enter" || e.key === " ") { e.preventDefault(); handleLoad(p.id); } }}
              className="w-full text-left p-3 border border-zinc-800 hover:border-cyan-400/60 transition-colors rounded-tactical group cursor-pointer focus:outline-none focus:border-cyan-400"
            >
              <div className="flex items-center justify-between mb-1">
                <div className="flex items-center gap-2">
                  <span className="font-mono-tech text-[10px] uppercase tracking-wider text-cyan-300">
                    {p.genre}
                  </span>
                  <span className="text-zinc-700">·</span>
                  <span className="font-mono-tech text-[10px] text-zinc-400">
                    {p.bpm} BPM
                  </span>
                  <span className="text-zinc-700">·</span>
                  <span className="font-mono-tech text-[10px] text-zinc-400">
                    {p.bars} bars
                  </span>
                </div>
                <button
                  data-testid={`history-delete-${p.id}`}
                  onClick={(e) => handleDelete(e, p.id)}
                  className="text-zinc-600 hover:text-red-400 p-1"
                  aria-label="Delete"
                >
                  <Trash2 size={13} strokeWidth={1.5} />
                </button>
              </div>
              <div className="font-display font-bold text-zinc-100 text-base">
                {p.key}
              </div>
              <div className="font-mono-tech text-[10px] text-zinc-500 mt-1">
                {p.mood} · {p.creativity_mode} · {(p.progression_roman || []).join(" → ")}
              </div>
            </div>
          ))}
        </div>
      </SheetContent>
    </Sheet>
  );
}
