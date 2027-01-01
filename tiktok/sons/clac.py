# Fabrique clac.wav : quelqu'un devient statue (petit choc de pierre, sec et rond, sans aigu agressif). python3 clac.py
import os, wave
import numpy as np
SR = 48000; t = np.arange(int(SR * 0.42)) / SR; g = np.random.default_rng(7)
corps = sum(a * np.sin(2 * np.pi * f * t + p) * np.exp(-t / d) for f, a, d, p in ((196, 0.9, 0.055, 0), (523, 0.55, 0.045, 0.6), (1046, 0.34, 0.032, 1.1), (1730, 0.16, 0.02, 0.3)))
bruit = np.convolve(g.standard_normal(len(t)), np.hanning(17) / np.hanning(17).sum(), 'same')   # grain adouci sous ~5 kHz
grain = bruit * (np.exp(-t / 0.012) * 0.8 + 0.12 * np.exp(-((t - 0.07) / 0.02) ** 2) + 0.07 * np.exp(-((t - 0.13) / 0.025) ** 2))
s = (corps + grain) * np.minimum(1, t / 0.0015) * np.minimum(1, (t[-1] - t) / 0.05); s = s / np.abs(s).max() * 0.7
with wave.open(os.path.join(os.path.dirname(os.path.abspath(__file__)), 'clac.wav'), 'wb') as w:
    w.setnchannels(1); w.setsampwidth(2); w.setframerate(SR); w.writeframes((s * 32767).astype('<i2').tobytes())
