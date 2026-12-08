#!/usr/bin/env python3
"""
Deterministic 60-second original ambient score.
Usage: python3 build/score.py [output.wav]
"""
import math
import sys
import wave
from pathlib import Path
import numpy as np

SR = 48000
DURATION = 60.0


def make_score(output):
    t = np.arange(int(SR * DURATION), dtype=np.float64) / SR
    audio = np.zeros_like(t)
    chords = [
        [220.00, 261.63, 329.63, 392.00, 493.88],
        [174.61, 261.63, 349.23, 440.00, 523.25],
        [261.63, 329.63, 392.00, 493.88, 587.33],
        [196.00, 246.94, 392.00, 440.00, 587.33],
    ]

    segment = DURATION / 4.0
    master = np.zeros_like(t)
    for i, chord in enumerate(chords):
        start = i * segment
        mask = np.clip((t - start) / 1.5, 0.0, 1.0)
        fade_out = np.clip((start + segment + 1.5 - t) / 1.5, 0.0, 1.0)
        env = mask * fade_out
        pad = np.zeros_like(t)
        for j, freq in enumerate(chord):
            detune = (-0.004 if j % 2 == 0 else 0.004) * (j + 1)
            pad += (np.sin(2 * np.pi * freq * (1 + detune) * t) +
                    0.42 * np.sin(2 * np.pi * (freq * 2.01) * t +
                                 0.37 * j))
        master += env * pad / (len(chord) * 1.55)

    arp_notes = [220.0, 261.63, 329.63, 392.0, 493.88,
                 349.23, 440.0, 523.25, 392.0, 587.33]
    arp = np.zeros_like(t)
    step = 0.75
    for n, freq in enumerate(arp_notes):
        for onset in np.arange(n * step, DURATION, step * len(arp_notes)):
            local = t - onset
            if np.all(local < 0):
                continue
            note_env = np.exp(-np.clip(local - 0.10, 0.0, None) * 2.1)
            attack = np.clip(local / 0.035, 0.0, 1.0)
            note_env *= attack
            arp += np.sin(2 * np.pi * freq * t) * note_env
    arp *= 0.055

    shimmer = master.copy()
    delay = int(0.375 * SR)
    feedback = np.zeros_like(t)
    if len(shimmer) > delay:
        feedback[delay:] += shimmer[:-delay] * 0.22
        feedback[2 * delay:] += shimmer[:-2 * delay] * 0.07

    fade = np.sin(np.clip(t / 3.0, 0.0, 1.0) * math.pi / 2)
    fade *= np.sin(np.clip((DURATION - t) / 4.0, 0.0, 1.0) * math.pi / 2)
    mix = (master * 0.78 + arp + feedback * 0.20) * fade
    mix = np.tanh(mix * 1.35) * 0.78
    stereo = np.stack((mix * 0.96 + arp * 0.12,
                       mix * 0.96 - arp * 0.12), axis=1)
    pcm = np.clip(stereo * 32767.0, -32768, 32767).astype("<i2")

    output = Path(output)
    with wave.open(str(output), "wb") as wav:
        wav.setnchannels(2)
        wav.setsampwidth(2)
        wav.setframerate(SR)
        wav.writeframes(pcm.tobytes())


if __name__ == "__main__":
    make_score(sys.argv[1] if len(sys.argv) > 1 else "build/score.wav")
