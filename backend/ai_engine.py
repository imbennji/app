"""AI-driven melody and sound design layer using Emergent LLM Key (Claude Sonnet 4.5)."""
import json
import logging
import os
import re
import uuid
from emergentintegrations.llm.chat import LlmChat, UserMessage

from data import SOUND_DEFAULTS

logger = logging.getLogger(__name__)


def _llm_chat(system_message: str) -> LlmChat:
    api_key = os.environ.get("EMERGENT_LLM_KEY")
    return LlmChat(
        api_key=api_key,
        session_id=f"midi-gen-{uuid.uuid4()}",
        system_message=system_message,
    ).with_model("anthropic", "claude-sonnet-4-5-20250929")


def _extract_json(text: str):
    """Strip markdown fences and extract first JSON object/array."""
    if not text:
        return None
    text = text.strip()
    # Strip ```json ... ``` fences
    fence = re.search(r"```(?:json)?\s*([\s\S]+?)\s*```", text)
    if fence:
        text = fence.group(1)
    # Find first { or [
    start = None
    for i, ch in enumerate(text):
        if ch in "{[":
            start = i
            break
    if start is None:
        return None
    snippet = text[start:]
    try:
        return json.loads(snippet)
    except json.JSONDecodeError:
        # Try trimming trailing junk
        for end in range(len(snippet), 0, -1):
            try:
                return json.loads(snippet[:end])
            except json.JSONDecodeError:
                continue
    return None


async def ai_main_melody(genre: str, key_name: str, scale_type: str, mood: str,
                         progression_names: list, bars: int, complexity: str,
                         scale_pcs: list, chord_top_midi: int):
    """Ask LLM to compose main melody as JSON list of notes.
    Each note: {midi: int, start: float (in 1/16th steps), duration: float, velocity: int}
    Returns list or None on failure.
    """
    sys = (
        "You are a top-tier music producer composing emotional, loopable melodies. "
        "Always reply with ONLY a JSON array of note objects, no prose, no markdown."
    )
    bars_total_steps = bars * 16
    prompt = f"""Compose a MAIN MELODY for a {genre} track in {key_name} ({scale_type}), mood: {mood}, complexity: {complexity}.
Chord progression (one chord per bar, repeats): {progression_names}.
Pattern length: {bars} bars = {bars_total_steps} sixteenth-note steps.

STRICT RULES:
- Output a JSON array of note objects: {{"midi": int, "start": float, "duration": float, "velocity": int}}
- "start" is the position in 1/16 steps from 0 to {bars_total_steps - 1}.
- "duration" is in 1/16 steps (use 1, 2, 4, or 8 only).
- Use ONLY MIDI pitches whose pitch-class is in this allowed set: {scale_pcs}.
- Keep MIDI pitches in range [{chord_top_midi + 12}, {chord_top_midi + 24}] (one to two octaves above chord top).
- Genre feel:
  - trap: sparse 6-10 notes total, syncopated, emotional leaps
  - pop: catchy 12-16 notes, mostly 1/8 grid, singable
  - house: 10-14 notes, groove-driven, repeats with slight variation
  - techno: minimal 6-10 notes, hypnotic repetition
- No two notes overlap. Notes do not exceed pattern end ({bars_total_steps}).
- velocity between 70 and 110.
- Make it loopable: bar 1 should flow naturally back into bar 1 again.

Return ONLY the JSON array."""
    try:
        chat = _llm_chat(sys)
        resp = await chat.send_message(UserMessage(text=prompt))
        notes = _extract_json(resp)
        if not isinstance(notes, list):
            return None
        return _validate_notes(notes, bars_total_steps, scale_pcs)
    except Exception as e:
        logger.warning(f"AI main melody failed: {e}")
        return None


async def ai_counter_melody(genre: str, key_name: str, scale_type: str, mood: str,
                            progression_names: list, bars: int,
                            scale_pcs: list, chord_top_midi: int):
    sys = (
        "You write subtle, repeating counter melodies that fill gaps. "
        "Reply with ONLY a JSON array of notes, no prose."
    )
    bars_total_steps = bars * 16
    prompt = f"""Compose a COUNTER MELODY for {genre} in {key_name} ({scale_type}), mood: {mood}.
Chords: {progression_names}. Length: {bars} bars ({bars_total_steps} sixteenth steps).

RULES:
- JSON array: {{"midi": int, "start": float, "duration": float, "velocity": int}}
- Pitch class must be in {scale_pcs}.
- MIDI pitch range: [{chord_top_midi}, {chord_top_midi + 12}].
- Keep it simple and repeating (3-6 notes per bar).
- Should fill gaps in the main melody, sit BELOW it.
- velocity 55-80.
- No overlaps. start < {bars_total_steps}.

Return ONLY the JSON array."""
    try:
        chat = _llm_chat(sys)
        resp = await chat.send_message(UserMessage(text=prompt))
        notes = _extract_json(resp)
        if not isinstance(notes, list):
            return None
        return _validate_notes(notes, bars_total_steps, scale_pcs)
    except Exception as e:
        logger.warning(f"AI counter melody failed: {e}")
        return None


async def ai_sound_design(genre: str, key_name: str, mood: str, scale_type: str):
    """Generate creative sound design suggestions for all 5 layers."""
    sys = (
        "You are a sound designer for modern music producers. "
        "Reply with ONLY a JSON object, no prose, no markdown."
    )
    prompt = f"""Suggest sound TYPES for a {genre} track in {key_name} ({scale_type}), mood: {mood}.

Output a JSON object with these exact keys: chords, main_melody, counter_melody, pad, texture, drums.
Each value must be an object with keys: type, tone, texture, role.

- "type" is the instrument/sound category (NOT a specific plugin name). Examples: "soft electric piano", "bell pluck", "warm analog pad", "shimmer arp", "soft mallet".
- "tone" describes the sonic color (e.g., "bright, crystalline", "dark, distorted", "warm, dampened").
- "texture" describes attack/sustain/feel (e.g., "sharp attack, clean tail", "soft, granular").
- "role" describes mix placement (e.g., "harmonic foundation", "primary emotional focus on top", "fills gaps").

Make suggestions GENRE-APPROPRIATE and MOOD-MATCHED. Be specific but stay generic enough to map to any synth/sampler.

Return ONLY the JSON object."""
    try:
        chat = _llm_chat(sys)
        resp = await chat.send_message(UserMessage(text=prompt))
        obj = _extract_json(resp)
        if not isinstance(obj, dict):
            return None
        result = {}
        for layer in ["chords", "main_melody", "counter_melody", "pad", "texture", "drums"]:
            v = obj.get(layer)
            if isinstance(v, dict) and all(k in v for k in ("type", "tone", "texture", "role")):
                result[layer] = {k: str(v[k]) for k in ("type", "tone", "texture", "role")}
            else:
                result[layer] = SOUND_DEFAULTS[layer]
        return result
    except Exception as e:
        logger.warning(f"AI sound design failed: {e}")
        return None


def _validate_notes(notes, total_steps: int, scale_pcs: list):
    """Filter to valid notes with pitch in scale, in range, sane durations."""
    out = []
    scale_set = set(scale_pcs)
    for n in notes:
        if not isinstance(n, dict):
            continue
        try:
            midi = int(n["midi"])
            start = float(n["start"])
            dur = float(n.get("duration", 2))
            vel = int(n.get("velocity", 90))
        except (KeyError, TypeError, ValueError):
            continue
        if midi < 0 or midi > 127:
            continue
        if (midi % 12) not in scale_set:
            continue
        if start < 0 or start >= total_steps:
            continue
        dur = max(0.5, min(dur, total_steps - start))
        vel = max(30, min(120, vel))
        out.append({"midi": midi, "start": start, "duration": dur, "velocity": vel})
    out.sort(key=lambda x: x["start"])
    return out
