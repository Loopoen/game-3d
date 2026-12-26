#!/usr/bin/env python3
"""Tong hop am thanh (WAV 16-bit mono) cho game: mua, quat, con trung, dong co xe, tieng duc go..."""
import os
import numpy as np
from scipy.io import wavfile

SR = 44100
OUT = "/home/loopoen/game-3d/Assets/Audio"
os.makedirs(OUT, exist_ok=True)


def tvec(dur):
    n = int(dur * SR)
    return np.arange(n, dtype=np.float64) / SR, n


def pn(n, lo, hi, seed, slope=0.0, soft=0.25):
    """Nhieu tuan hoan (loop lien mach) trong bang tan [lo, hi]."""
    rng = np.random.default_rng(seed)
    w = rng.normal(0, 1, n)
    W = np.fft.rfft(w)
    f = np.fft.rfftfreq(n, 1.0 / SR)
    H = np.zeros_like(f)
    lf = np.log2(np.maximum(f, 1.0))
    l0, l1 = np.log2(max(lo, 1.0)), np.log2(max(hi, 2.0))
    up = np.clip((lf - (l0 - soft * (l1 - l0))) / max(1e-6, soft * (l1 - l0)), 0, 1)
    dn = np.clip(((l1 + soft * (l1 - l0)) - lf) / max(1e-6, soft * (l1 - l0)), 0, 1)
    H = (up * dn) / np.maximum(f, 1.0) ** slope
    y = np.fft.irfft(W * H, n)
    return y / (np.max(np.abs(y)) + 1e-9)


def save(name, x, peak=0.85):
    x = np.asarray(x, dtype=np.float64)
    m = np.max(np.abs(x))
    if m > 1e-9:
        x = x / m * peak
    # fade 5ms dau/cuoi de tranh click voi am khong loop
    data = (np.clip(x, -1, 1) * 32767).astype(np.int16)
    wavfile.write(os.path.join(OUT, name), SR, data)
    print("audio", name, "%.2fs" % (len(data) / SR))


def env_exp(t, d):
    return np.exp(-t * d)


def rain(dur=10.0, seed=1, with_rumble=False):
    n = int(dur * SR)
    t = np.arange(n) / SR
    y = 0.55 * pn(n, 500, 7000, seed, slope=0.35) + 0.45 * pn(n, 120, 1300, seed + 1, slope=0.9)
    rng = np.random.default_rng(seed + 2)
    drops = np.zeros(n)
    for _ in range(int(dur * 28)):
        t0 = rng.uniform(0, dur - 0.06)
        f = rng.uniform(1400, 4200)
        d = rng.uniform(0.008, 0.03)
        L = int(0.07 * SR)
        tt = np.arange(L) / SR
        b = np.sin(2 * np.pi * f * tt) * np.exp(-tt / d) * rng.uniform(0.1, 0.35)
        i = int(t0 * SR)
        drops[i:i + L] += b[:max(0, min(L, n - i))]
    y = y + 1.4 * drops
    if with_rumble:
        y = y * 0.85 + 0.5 * pn(n, 35, 260, seed + 5, slope=1.3) * (0.7 + 0.3 * np.sin(2 * np.pi * (1 / dur) * t))
    return y


def fan(dur=4.0):
    n = int(dur * SR)
    t = np.arange(n) / SR
    y = 0.10 * np.sin(2 * np.pi * 50 * t) + 0.07 * np.sin(2 * np.pi * 100 * t) + 0.03 * np.sin(2 * np.pi * 200 * t)
    y += 0.55 * pn(n, 140, 900, 21, slope=0.8) * (0.45 + 0.55 * np.clip(np.sin(2 * np.pi * 12.5 * t), 0, 1) ** 2)
    y += 0.12 * pn(n, 1800, 4200, 22, slope=0.3) * (0.6 + 0.4 * np.sin(2 * np.pi * 25 * t))
    return y


def crickets(dur=8.0):
    n = int(dur * SR)
    t = np.arange(n) / SR
    y = np.zeros(n)
    for fc, fp, ph, g in [(4400.0, 28.0, 0.0, 1.0), (4850.0, 34.0, 0.3, 0.8), (5250.0, 41.0, 0.6, 0.6), (3900.0, 22.0, 0.15, 0.7)]:
        pulse = np.clip(np.sin(2 * np.pi * fp * t + ph), 0, 1) ** 3
        slow = 0.55 + 0.45 * np.sin(2 * np.pi * (1.0 / dur) * t * 2 + ph * 3)
        y += g * np.sin(2 * np.pi * fc * t) * pulse * slow
    y = y * 0.22 + 0.32 * pn(n, 350, 2600, 31, slope=0.7)
    return y


def wind(dur=8.0):
    n = int(dur * SR)
    t = np.arange(n) / SR
    y = pn(n, 60, 480, 41, slope=1.0) * (0.55 + 0.45 * np.sin(2 * np.pi * (1 / dur) * t + 0.8))
    y += 0.22 * pn(n, 300, 1300, 42, slope=0.8) * (0.5 + 0.5 * np.sin(2 * np.pi * (3 / dur) * t))
    return y


def engine(dur=4.0):
    n = int(dur * SR)
    t = np.arange(n) / SR
    f0 = 26.0
    y = np.zeros(n)
    rng = np.random.default_rng(51)
    for k in range(1, 14):
        y += (1.0 / k ** 1.05) * np.sin(2 * np.pi * k * f0 * t + rng.uniform(0, 6.28))
    pulse = (0.5 + 0.5 * np.sin(2 * np.pi * f0 * t)) ** 4
    y += 1.6 * pn(n, 110, 900, 52, slope=0.6) * pulse
    W = np.fft.rfft(y)
    f = np.fft.rfftfreq(n, 1.0 / SR)
    y = np.fft.irfft(W / (1.0 + (f / 1400.0) ** 3), n)
    y *= 1.0 + 0.05 * np.sin(2 * np.pi * 0.5 * t) + 0.03 * np.sin(2 * np.pi * 1.0 * t + 1.0)
    return y


def engine_start(dur=1.9):
    n = int(dur * SR)
    t = np.arange(n) / SR
    # tan so no may: 15 -> 62 -> 40 Hz
    f = np.where(t < 0.9, 15 + (62 - 15) * np.clip(t / 0.9, 0, 1) ** 0.7, 62 - 22 * np.clip((t - 0.9) / 0.6, 0, 1))
    ph = 2 * np.pi * np.cumsum(f) / SR
    y = np.zeros(n)
    for k in range(1, 10):
        y += (1.0 / k ** 1.1) * np.sin(k * ph)
    env = np.clip(t / 0.06, 0, 1) * np.clip((dur - t) / 0.3, 0, 1)
    pulse = (0.5 + 0.5 * np.sin(ph)) ** 4
    y = y * env + 1.2 * pn(n, 110, 900, 53, slope=0.6) * pulse * env
    W = np.fft.rfft(y)
    fr = np.fft.rfftfreq(n, 1.0 / SR)
    y = np.fft.irfft(W / (1.0 + (fr / 1500.0) ** 3), n)
    return y


def knock(dur=0.55):
    n = int(dur * SR)
    t = np.arange(n) / SR
    y = np.zeros(n)
    for delay, g in [(0.0, 1.0), (0.085, 0.35)]:
        tt = t - delay
        m = tt >= 0
        seg = np.zeros(n)
        for f, d, a in [(168, 34, 1.0), (295, 58, 0.62), (486, 105, 0.42), (705, 160, 0.22), (1120, 230, 0.1)]:
            seg += a * np.exp(-np.maximum(tt, 0) * d) * np.sin(2 * np.pi * f * tt + 0.3)
        click = np.exp(-np.maximum(tt, 0) * 420) * np.sin(2 * np.pi * 2600 * tt) * 0.5
        seg = (seg + click) * m
        y += g * seg
    return y


def phone_ring(dur=2.4):
    n = int(dur * SR)
    t = np.arange(n) / SR
    y = np.zeros(n)
    for (a, b) in [(0.0, 0.32), (0.38, 0.70), (1.3, 1.62), (1.68, 2.0)]:
        m = (t >= a) & (t < b)
        tt = t[m] - a
        env = np.clip(tt / 0.008, 0, 1) * np.clip((b - a - tt) / 0.02, 0, 1)
        trill = 0.5 + 0.5 * np.sign(np.sin(2 * np.pi * 22 * tt))
        y[m] += (np.sin(2 * np.pi * 1180 * tt) + 0.8 * np.sin(2 * np.pi * 1490 * tt) + 0.3 * np.sin(2 * np.pi * 2360 * tt)) * trill * env * 0.6
    return y


def phone_buzz(dur=0.95):
    n = int(dur * SR)
    t = np.arange(n) / SR
    car = np.sin(2 * np.pi * 148 * t) + 0.5 * np.sin(2 * np.pi * 296 * t) + 0.2 * np.sign(np.sin(2 * np.pi * 148 * t))
    am = np.clip(np.sin(2 * np.pi * 31 * t), -1, 1) ** 2
    env = np.zeros(n)
    for (a, b) in [(0.0, 0.34), (0.42, 0.76)]:
        env += ((t >= a) & (t < b)) * 1.0
    env = np.convolve(env, np.ones(400) / 400, mode="same")
    return car * am * env


def click(dur=0.07, f=1750.0):
    t, n = tvec(dur)
    return np.exp(-t * 95) * np.sin(2 * np.pi * f * t) + 0.5 * np.exp(-t * 180) * np.sin(2 * np.pi * f * 1.9 * t)


def step(dur=0.22, seed=61, lo=60, hi=380, dec=30):
    t, n = tvec(dur)
    y = pn(n, lo, hi, seed, slope=0.5) * np.exp(-t * dec)
    y += 0.25 * pn(n, 800, 2500, seed + 1, slope=0.2) * np.exp(-t * 120)
    fade = np.clip((dur - t) / 0.04, 0, 1)
    return y * fade


def door_creak(dur=1.35):
    t, n = tvec(dur)
    f = 420 + 170 * np.sin(2 * np.pi * 0.85 * t) + 35 * np.sin(2 * np.pi * 9.5 * t)
    ph = 2 * np.pi * np.cumsum(f) / SR
    rough = 0.55 + 0.45 * np.sign(np.sin(2 * np.pi * 27 * t))
    y = np.sin(ph) * rough + 0.4 * np.sin(2 * ph) * rough
    env = np.sin(np.clip(t / dur, 0, 1) * np.pi) ** 0.8
    y = y * env + 0.15 * pn(n, 300, 2500, 71) * env
    W = np.fft.rfft(y)
    fr = np.fft.rfftfreq(n, 1.0 / SR)
    return np.fft.irfft(W / (1.0 + (fr / 2600.0) ** 4), n)


def door_close(dur=0.5):
    t, n = tvec(dur)
    y = 1.0 * np.exp(-t * 26) * np.sin(2 * np.pi * 72 * t + 0.4) + 0.7 * pn(n, 70, 520, 81, slope=0.4) * np.exp(-t * 38)
    latch = np.zeros(n)
    i0 = int(0.11 * SR)
    tt = t[:n - i0]
    latch[i0:] = (np.exp(-tt * 130) * np.sin(2 * np.pi * 1500 * tt) + 0.6 * np.exp(-tt * 200) * np.sin(2 * np.pi * 2300 * tt)) * 0.4
    return y + latch


def wheelchair(dur=1.5):
    t, n = tvec(dur)
    y = 0.32 * pn(n, 50, 240, 91, slope=0.6) * (0.7 + 0.3 * np.sin(2 * np.pi * 3.2 * t))
    for a in [0.05, 0.48, 0.9]:
        L = int(0.2 * SR)
        tt = np.arange(L) / SR
        f = 780 + 380 * np.clip(tt / 0.16, 0, 1) - 90 * np.sin(2 * np.pi * 13 * tt)
        ph = 2 * np.pi * np.cumsum(f) / SR
        sq = np.sin(ph) * (0.6 + 0.4 * np.sign(np.sin(2 * np.pi * 52 * tt))) * np.sin(np.clip(tt / 0.18, 0, 1) * np.pi) ** 0.7
        i = int(a * SR)
        if i + L <= n:
            y[i:i + L] += 0.55 * sq
    return y


def clock_tick(dur=0.13):
    t, n = tvec(dur)
    y = 0.7 * pn(n, 1800, 6000, 95, slope=0.1) * np.exp(-t * 190) + 0.5 * np.exp(-t * 75) * np.sin(2 * np.pi * 1050 * t) + 0.2 * np.exp(-t * 120) * np.sin(2 * np.pi * 2480 * t)
    return y


def fluoro_buzz(dur=3.0):
    n = int(dur * SR)
    t = np.arange(n) / SR
    y = np.zeros(n)
    for k in range(1, 9):
        y += (0.3 / k) * np.sin(2 * np.pi * 100 * k * t + k)
    y += 0.1 * pn(n, 1500, 7000, 101, slope=0.2)
    y *= 1.0 + 0.2 * np.sin(2 * np.pi * 2 * t) + 0.1 * np.sin(2 * np.pi * 6 * t)
    return y


def hospital_tone(dur=8.0):
    n = int(dur * SR)
    t = np.arange(n) / SR
    y = 0.35 * pn(n, 28, 420, 111, slope=1.2) * (0.75 + 0.25 * np.sin(2 * np.pi * (1 / dur) * t))
    y += 0.06 * np.sin(2 * np.pi * 60 * t) + 0.04 * np.sin(2 * np.pi * 120 * t) + 0.02 * np.sin(2 * np.pi * 180 * t)
    y += 0.16 * pn(n, 600, 2400, 112, slope=0.8) * (0.7 + 0.3 * np.sin(2 * np.pi * (2 / dur) * t + 0.5))
    return y


def cough(dur=0.95):
    t, n = tvec(dur)
    y = np.zeros(n)
    for a, L, g in [(0.0, 0.16, 1.0), (0.24, 0.22, 0.8), (0.55, 0.2, 0.45)]:
        i = int(a * SR)
        m = min(n - i, int(L * SR))
        if m <= 0:
            continue
        tt = np.arange(m) / SR
        e = np.clip(tt / 0.012, 0, 1) * np.exp(-tt / (L * 0.32))
        rough = 0.6 + 0.4 * np.sin(2 * np.pi * (64 - 90 * tt) * tt)
        y[i:i + m] += g * pn(m, 380, 2300, 121 + int(a * 10), slope=0.5) * e * rough
    return y


def birds(dur=10.0):
    n = int(dur * SR)
    t = np.arange(n) / SR
    y = 0.45 * wind(dur)[:n] * 0.8 + 0.25 * pn(n, 3000, 9000, 131, slope=0.2) * (0.5 + 0.5 * np.sin(2 * np.pi * 0.2 * t))
    rng = np.random.default_rng(132)
    for _ in range(18):
        t0 = rng.uniform(0, dur)
        base = rng.uniform(2300, 4200)
        notes = rng.integers(2, 5)
        for k in range(notes):
            a = t0 + k * rng.uniform(0.09, 0.13)
            d = rng.uniform(0.05, 0.11)
            L = int(d * SR)
            tt = np.arange(L) / SR
            f = base * (1 + 0.25 * np.sin(np.pi * tt / d)) * rng.uniform(0.92, 1.1)
            ph = 2 * np.pi * np.cumsum(f) / SR
            ch = np.sin(ph) * np.sin(np.pi * tt / d) ** 1.3 * rng.uniform(0.15, 0.4)
            i = int((a % dur) * SR)
            if i + L <= n:
                y[i:i + L] += ch
    return y


def pen_scratch(dur=0.8):
    t, n = tvec(dur)
    env = np.zeros(n)
    for a, b in [(0.0, 0.2), (0.28, 0.5), (0.56, 0.76)]:
        m = (t >= a) & (t < b)
        tt = (t[m] - a) / (b - a)
        env[m] = np.sin(tt * np.pi) ** 0.6 * (0.55 + 0.45 * np.abs(np.sin(2 * np.pi * 9 * tt)))
    y = pn(n, 1700, 5200, 141, slope=0.15) * env + 0.3 * pn(n, 300, 900, 142) * env
    return y


def dust_fall(dur=1.3):
    n = int(dur * SR)
    y = 0.22 * pn(n, 2500, 8000, 151, slope=0.1) * np.clip(np.sin(np.arange(n) / SR / dur * np.pi), 0, 1) ** 2
    rng = np.random.default_rng(152)
    for _ in range(70):
        t0 = rng.uniform(0.02, dur - 0.08)
        L = int(rng.uniform(0.008, 0.03) * SR)
        tt = np.arange(L) / SR
        f = rng.uniform(1800, 5200)
        b = np.sin(2 * np.pi * f * tt) * np.exp(-tt * rng.uniform(120, 300)) * rng.uniform(0.1, 0.5)
        i = int(t0 * SR)
        y[i:i + L] += b
    return y


def sting(dur=4.2):
    t, n = tvec(dur)
    env = np.sin(np.clip(t / dur, 0, 1) * np.pi) ** 1.6
    y = (np.sin(2 * np.pi * 55 * t) + 0.55 * np.sin(2 * np.pi * 82.6 * t + 0.4) + 0.25 * np.sin(2 * np.pi * 110.3 * t)) * env
    y += 0.05 * np.sin(2 * np.pi * 2637 * t) * (0.5 + 0.5 * np.sin(2 * np.pi * 2.75 * t)) * env
    y += 0.12 * pn(n, 100, 600, 161, slope=1.0) * env
    return y


def ink_whoosh(dur=0.7):
    t, n = tvec(dur)
    env = np.exp(-((t - 0.14) / 0.12) ** 2) + 0.4 * np.sin(np.clip(t / dur, 0, 1) * np.pi)
    return pn(n, 90, 700, 171, slope=1.0) * env


def heartbeat(dur=1.0):
    t, n = tvec(dur)
    y = np.zeros(n)
    for a, g in [(0.02, 1.0), (0.26, 0.7)]:
        tt = np.clip(t - a, 0, None)
        y += g * np.exp(-tt * 22) * np.sin(2 * np.pi * 58 * tt) * (t >= a)
    return y


def ui_tick():
    return click(0.05, 980.0)


if __name__ == "__main__":
    save("rain.wav", rain(10.0, 1), 0.7)
    save("city_rain.wav", rain(12.0, 3, with_rumble=True), 0.75)
    save("fan.wav", fan(4.0), 0.7)
    save("crickets.wav", crickets(8.0), 0.7)
    save("wind.wav", wind(8.0), 0.6)
    save("engine.wav", engine(4.0), 0.75)
    save("engine_start.wav", engine_start(1.9), 0.8)
    save("knock.wav", knock(0.55), 0.9)
    save("phone_ring.wav", phone_ring(2.4), 0.6)
    save("phone_buzz.wav", phone_buzz(0.95), 0.65)
    save("click.wav", click(), 0.6)
    save("step1.wav", step(0.22, 61, 60, 380, 30), 0.55)
    save("step2.wav", step(0.22, 63, 70, 420, 34), 0.55)
    save("step3.wav", step(0.22, 65, 55, 350, 28), 0.55)
    save("door_creak.wav", door_creak(1.35), 0.5)
    save("door_close.wav", door_close(0.5), 0.7)
    save("wheelchair.wav", wheelchair(1.5), 0.5)
    save("clock_tick.wav", clock_tick(0.13), 0.75)
    save("fluoro_buzz.wav", fluoro_buzz(3.0), 0.45)
    save("hospital_tone.wav", hospital_tone(8.0), 0.6)
    save("cough.wav", cough(0.95), 0.5)
    save("birds.wav", birds(10.0), 0.5)
    save("pen_scratch.wav", pen_scratch(0.8), 0.4)
    save("dust_fall.wav", dust_fall(1.3), 0.5)
    save("sting.wav", sting(4.2), 0.6)
    save("ink_whoosh.wav", ink_whoosh(0.7), 0.5)
    save("heartbeat.wav", heartbeat(1.0), 0.7)
    save("ui_tick.wav", ui_tick(), 0.5)
    print("DONE audio")
