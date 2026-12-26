"""Procedural game sound effects and ambience loops (numpy + the standard wave module).

    from gamekit3d import audio
    audio.write_wav("footstep_grass_1.wav", audio.footstep("grass", seed=1))
    audio.write_wav("wind_loop.wav", audio.wind_loop(12.0))

Everything is synthesised from noise and oscillators, so it is original and royalty free.
All functions return float32 mono samples in -1..1 at RATE Hz.
"""
import math
import wave

import numpy as np

RATE = 44100


def write_wav(path, samples, rate=RATE):
    """Write mono 16-bit PCM."""
    s = np.clip(np.asarray(samples, np.float64), -1.0, 1.0)
    pcm = (s * 32767.0).astype("<i2")
    with wave.open(path, "wb") as w:
        w.setnchannels(1)
        w.setsampwidth(2)
        w.setframerate(rate)
        w.writeframes(pcm.tobytes())
    return path


def _onepole_lp(x, cutoff, rate=RATE):
    a = math.exp(-2.0 * math.pi * cutoff / rate)
    y = np.empty_like(x)
    acc = 0.0
    for i in range(len(x)):          # short buffers only (effects); loops use _fft_band
        acc = (1 - a) * x[i] + a * acc
        y[i] = acc
    return y


def _fft_band(x, lo, hi, rate=RATE, slope=1.0):
    """Zero-phase band filter in the frequency domain (soft edges). Periodic: good for loops."""
    n = len(x)
    X = np.fft.rfft(x)
    f = np.fft.rfftfreq(n, 1.0 / rate)
    g = np.ones_like(f)
    if lo > 0:
        g *= 1.0 / (1.0 + (lo / np.maximum(f, 1e-3)) ** (2 * slope))
    if hi > 0:
        g *= 1.0 / (1.0 + (f / hi) ** (2 * slope))
    return np.fft.irfft(X * g, n)


def _norm(x, peak=0.9):
    m = np.max(np.abs(x))
    return (x / m * peak).astype(np.float32) if m > 0 else x.astype(np.float32)


def _env(n, attack, decay, rate=RATE):
    t = np.arange(n) / rate
    a = np.clip(t / max(attack, 1e-4), 0, 1)
    return a * np.exp(-np.maximum(t - attack, 0) / max(decay, 1e-4))


def footstep(surface="grass", seed=0, rate=RATE):
    """One footstep. surface: grass (soft swish + crunch), dirt (thud + grit), stone (click + tap),
    wood (hollow knock)."""
    rng = np.random.default_rng(seed)
    dur = {"grass": 0.32, "dirt": 0.26, "stone": 0.2, "wood": 0.28}.get(surface, 0.3)
    n = int(dur * rate)
    t = np.arange(n) / rate
    noise = rng.standard_normal(n)
    if surface == "grass":
        swish = _fft_band(noise, 900, 6500) * _env(n, 0.012, 0.09)
        # leaf crunch: sparse clicks
        clicks = np.zeros(n)
        for _ in range(int(rng.integers(14, 26))):
            i = int(rng.integers(int(0.005 * rate), int(0.16 * rate)))
            ln = int(rng.integers(30, 160))
            clicks[i:i + ln] += rng.standard_normal(min(ln, n - i)) * np.exp(-np.arange(min(ln, n - i)) / 25.0) * rng.uniform(0.3, 1)
        clicks = _fft_band(clicks, 1800, 9000)
        thud = np.sin(2 * math.pi * rng.uniform(70, 95) * t) * _env(n, 0.004, 0.035)
        x = swish * 0.8 + clicks * 0.55 + thud * 0.5
    elif surface == "dirt":
        x = _fft_band(noise, 200, 2500) * _env(n, 0.006, 0.06) + np.sin(2 * math.pi * 80 * t) * _env(n, 0.003, 0.05) * 0.8
    elif surface == "stone":
        x = _fft_band(noise, 1500, 9000) * _env(n, 0.002, 0.03) + np.sin(2 * math.pi * 180 * t) * _env(n, 0.002, 0.02) * 0.5
    else:
        x = np.sin(2 * math.pi * rng.uniform(140, 180) * t) * _env(n, 0.003, 0.08) + _fft_band(noise, 400, 3000) * _env(n, 0.003, 0.03) * 0.5
    x *= np.clip((n - np.arange(n)) / (0.02 * rate), 0, 1)          # fade out tail
    return _norm(x, rng.uniform(0.75, 0.9))


def land(seed=0, rate=RATE):
    """Landing after a jump on grass: a heavier footstep."""
    a = footstep("grass", seed, rate)
    b = footstep("dirt", seed + 7, rate)
    n = max(len(a), len(b))
    x = np.zeros(n)
    x[:len(a)] += a
    x[:len(b)] += b * 0.8
    return _norm(x, 0.95)


def _loop_fade(x, rate=RATE, fade=0.5):
    """Make a buffer loop seamlessly by crossfading its end into its start."""
    k = int(fade * rate)
    if len(x) <= 2 * k:
        return x
    head, tail = x[:k].copy(), x[-k:].copy()
    w = np.linspace(0, 1, k)
    x = x[:-k].copy()
    x[:k] = head * w + tail * (1 - w)
    return x


def wind_loop(seconds=14.0, seed=0, rate=RATE):
    """Soft outdoor wind with slow gusts; loops seamlessly."""
    rng = np.random.default_rng(seed)
    n = int((seconds + 0.5) * rate)
    brown = np.cumsum(rng.standard_normal(n))
    brown -= np.linspace(brown[0], brown[-1], n)
    body = _fft_band(brown, 60, 700)
    hiss = _fft_band(rng.standard_normal(n), 900, 4000) * 0.25
    t = np.arange(n) / rate
    gust = 0.55 + 0.45 * np.sin(2 * math.pi * t / seconds * 2 + 0.3) * np.sin(2 * math.pi * t / seconds * 3 + 1.1)
    x = (body / (np.std(body) + 1e-9) * 0.9 + hiss / (np.std(hiss) + 1e-9) * 0.18) * gust
    return _norm(_loop_fade(x, rate), 0.6)


def birds_loop(seconds=20.0, seed=0, rate=RATE):
    """Daytime birdsong: a few distant, original chirp phrases scattered over the loop."""
    rng = np.random.default_rng(seed)
    n = int(seconds * rate)
    x = np.zeros(n)
    t_now = 0.3
    while t_now < seconds - 1.0:
        kind = rng.integers(0, 3)
        f0 = rng.uniform(2600, 4800)
        notes = int(rng.integers(2, 7))
        amp = rng.uniform(0.25, 1.0)
        for k in range(notes):
            d = rng.uniform(0.05, 0.14)
            m = int(d * rate)
            tt = np.arange(m) / rate
            if kind == 0:     # down-sweep whistle
                f = f0 * (1.15 - 0.35 * tt / d)
            elif kind == 1:   # up-chirp
                f = f0 * (0.8 + 0.45 * tt / d)
            else:             # warble
                f = f0 * (1 + 0.08 * np.sin(2 * math.pi * 38 * tt))
            ph = 2 * math.pi * np.cumsum(f) / rate
            tone = np.sin(ph) + 0.18 * np.sin(2 * ph)
            e = np.sin(np.pi * np.clip(tt / d, 0, 1)) ** 2
            i0 = int(t_now * rate)
            seg = (tone * e * amp)[:max(0, min(m, n - i0))]
            x[i0:i0 + len(seg)] += seg
            t_now += d + rng.uniform(0.02, 0.09)
        t_now += rng.uniform(0.6, 2.6)
    x = _fft_band(x, 1500, 9000)
    return _norm(_loop_fade(x + _fft_band(rng.standard_normal(n), 2000, 6000) * 0.004, rate), 0.35)


def crickets_loop(seconds=10.0, seed=0, rate=RATE):
    """Night crickets: pulsed 4-5 kHz chirps from a few insects at different rates."""
    rng = np.random.default_rng(seed)
    n = int(seconds * rate)
    t = np.arange(n) / rate
    x = np.zeros(n)
    for _ in range(4):
        f = rng.uniform(4200, 5200)
        rate_hz = rng.uniform(1.6, 3.2)
        pulse = (np.sin(2 * math.pi * rate_hz * t + rng.uniform(0, 6.28)) > 0.6).astype(float)
        trill = (np.sin(2 * math.pi * 30 * t) > 0).astype(float)
        e = _fft_band(pulse * trill, 0, 400)
        x += np.sin(2 * math.pi * f * t) * np.clip(e, 0, None) * rng.uniform(0.3, 1.0)
    return _norm(_loop_fade(x, rate, 0.25), 0.25)


def write_demo_sounds(folder, seed=0):
    """All sounds the Unity playable demo uses. Returns {name: relative file}."""
    import os
    os.makedirs(folder, exist_ok=True)
    out = {}
    for i in range(4):
        out["footstep_grass_%d" % (i + 1)] = write_wav(os.path.join(folder, "footstep_grass_%d.wav" % (i + 1)), footstep("grass", seed + i))
    out["land_grass"] = write_wav(os.path.join(folder, "land_grass.wav"), land(seed))
    out["wind_loop"] = write_wav(os.path.join(folder, "wind_loop.wav"), wind_loop(14.0, seed))
    out["birds_loop"] = write_wav(os.path.join(folder, "birds_loop.wav"), birds_loop(20.0, seed))
    out["crickets_loop"] = write_wav(os.path.join(folder, "crickets_loop.wav"), crickets_loop(10.0, seed))
    return {k: os.path.basename(v) for k, v in out.items()}
