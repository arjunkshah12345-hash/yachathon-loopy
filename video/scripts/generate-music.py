#!/usr/bin/env python3
"""High-energy launch bed — 152 BPM, punchy four-on-the-floor."""

from __future__ import annotations

import math
import struct
import wave
from pathlib import Path

SAMPLE_RATE = 44100
BPM = 152
BEAT = 60.0 / BPM
DURATION = 77.0
OUT = Path(__file__).resolve().parent.parent / "public" / "launch-music.wav"


def env(t: float, attack: float, release: float, gate: float) -> float:
    if t < 0 or t > gate:
        return 0.0
    if t < attack:
        return t / attack
    if t > gate - release:
        return max(0.0, (gate - t) / release)
    return 1.0


def kick(t: float) -> float:
    phase = t % BEAT
    if phase > 0.14:
        return 0.0
    freq = 110 * math.exp(-phase * 32)
    return math.sin(2 * math.pi * freq * phase) * env(phase, 0.001, 0.09, 0.14) * 1.0


def snare(t: float) -> float:
    phase = t % BEAT
    if not (BEAT * 0.48 < phase < BEAT * 0.48 + 0.1):
        return 0.0
    local = phase - BEAT * 0.48
    n = math.sin(t * 12011) * math.cos(t * 5011)
    return n * env(local, 0.001, 0.07, 0.1) * 0.42


def hat(t: float) -> float:
    phase = t % (BEAT / 2)
    if phase > 0.025:
        return 0.0
    return math.sin(t * 15013) * env(phase, 0.001, 0.015, 0.025) * 0.14


def bass(t: float) -> float:
    roots = [55.0, 55.0, 65.41, 73.42, 55.0, 82.41, 73.42, 65.41]
    bar = BEAT * 4
    idx = int((t % (bar * 2)) / bar) % len(roots)
    freq = roots[idx]
    phase = t % BEAT
    return math.sin(2 * math.pi * freq * t) * env(phase, 0.02, 0.08, BEAT) * 0.28


def chord(t: float) -> float:
    bar = BEAT * 8
    step = int(t / bar) % 2
    freqs = [220.0, 277.18, 329.63] if step == 0 else [196.0, 261.63, 329.63]
    return sum(math.sin(2 * math.pi * f * t) for f in freqs) / len(freqs) * 0.09


def riser(t: float) -> float:
    """Energy riser every 16 bars."""
    cycle = BEAT * 16
    local = t % cycle
    if local < cycle - 2.5:
        return 0.0
    p = (local - (cycle - 2.5)) / 2.5
    freq = 200 + p * 1200
    return math.sin(2 * math.pi * freq * t) * p * 0.12


def sample(t: float) -> float:
    v = kick(t) + snare(t) + hat(t) + bass(t) + chord(t) + riser(t)
    return max(-1.0, min(1.0, v * 0.95))


def main() -> None:
    OUT.parent.mkdir(parents=True, exist_ok=True)
    n = int(SAMPLE_RATE * DURATION)
    with wave.open(str(OUT), "w") as w:
        w.setnchannels(1)
        w.setsampwidth(2)
        w.setframerate(SAMPLE_RATE)
        frames = bytearray()
        for i in range(n):
            t = i / SAMPLE_RATE
            frames += struct.pack("<h", int(sample(t) * 32767))
        w.writeframes(frames)
    print(f"Wrote {OUT} ({DURATION}s @ {BPM} BPM)")


if __name__ == "__main__":
    main()
