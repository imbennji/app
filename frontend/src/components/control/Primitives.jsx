import React from "react";
import { cn } from "../../lib/utils";

/**
 * Tactical button with consistent active/inactive styling. Used across all
 * ControlPanel sections so we don't repeat the long className everywhere.
 */
export const TacticalButton = ({ active, onClick, testid, className, children, size = "md" }) => (
  <button
    data-testid={testid}
    onClick={onClick}
    className={cn(
      "border btn-tactical rounded-tactical text-zinc-300",
      size === "sm" ? "py-1.5 text-[10px] uppercase tracking-wider" : "py-2 text-xs",
      "font-mono-tech",
      active
        ? "bg-cyan-400/10 border-cyan-400 text-cyan-300"
        : "border-zinc-800 text-zinc-400 hover:border-zinc-600",
      className
    )}
  >
    {children}
  </button>
);

export const Section = ({ title, children, testid }) => (
  <div className="border-b border-zinc-800/70 pb-5 mb-5 last:border-b-0 last:mb-0 last:pb-0" data-testid={testid}>
    <div className="text-[10px] font-mono-tech tracking-[0.18em] text-zinc-500 mb-3 uppercase">{title}</div>
    <div className="space-y-3">{children}</div>
  </div>
);

export const FieldLabel = ({ children }) => (
  <div className="text-xs text-zinc-400 font-medium">{children}</div>
);
