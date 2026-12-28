#!/usr/bin/env python3
"""Tong hop am thanh (WAV 16-bit mono/stereo) cho game: mua, quat, nhac nen phong tro, con trung, dong co xe..."""
import os
import sys
import wave
import numpy as np

SR = 44100
OUT = os.path.abspath(os.path.join(os.path.dirname(__file__), "..", "Assets", "Audio"))
os.makedirs(OUT, exist_ok=True)


def tvec(dur):
    n = int(round(dur * SR))
    return np.arange(n, dtype=np.float64) / SR, n


def pn(n, lo, hi, seed, slope=0.0, soft=0.25):
    """Nhieu tuan hoan (loop lien mach) trong bang tan [lo, hi]."""
    rng = np.random.default_rng(seed)
    w = rng.normal(0, 1, n)
    W = np.fft.rfft(w)
    f = np.fft.rfftfreq(n, 1.0 / SR)
    lf = np.log2(np.maximum(f, 1.0))
    l0, l1 = np.log2(max(lo, 1.0)), np.log2(max(hi, 2.0))
    span = max(1e-6, soft * (l1 - l0))
    up = np.clip((lf - (l0 - span)) / span, 0, 1)
    dn = np.clip(((l1 + span) - lf) / span, 0, 1)
    H = (up * dn) / np.maximum(f, 1.0) ** slope
    y = np.fft.irfft(W * H, n)
    return y / (np.max(np.abs(y)) + 1e-9)


def pn_stereo(n, lo, hi, seed, slope=0.0, soft=0.25, width=0.55):
    """Nhieu stereo tuan hoan (mid/side) cho khong gian rong tu nhien."""
    a = pn(n, lo, hi, seed, slope=slope, soft=soft)
    b = pn(n, lo, hi, seed + 1000, slope=slope, soft=soft)
    mid = 0.5 * (a + b)
    side = 0.5 * (a - b)
    out = np.stack([mid + width * side, mid - width * side], axis=1)
    return out / (np.sqrt(np.mean(out * out)) + 1e-9) * 0.25


def lowpass_fft(x, cutoff, order=2.0):
    """Loc thong thap zero-phase tuan hoan (khong gay click tai diem noi loop)."""
    x = np.asarray(x, dtype=np.float64)
    n = x.shape[0]
    f = np.fft.rfftfreq(n, 1.0 / SR)
    H = 1.0 / (1.0 + (f / max(cutoff, 1.0)) ** (2.0 * order))
    if x.ndim == 1:
        return np.fft.irfft(np.fft.rfft(x) * H, n)
    return np.stack([np.fft.irfft(np.fft.rfft(x[:, ch]) * H, n) for ch in range(x.shape[1])], axis=1)


def bandpass_fft(x, lo, hi, order=2.0):
    """Loc thong dai zero-phase tuan hoan cho mang 1D hoac stereo (n, 2)."""
    x = np.asarray(x, dtype=np.float64)
    n = x.shape[0]
    f = np.fft.rfftfreq(n, 1.0 / SR)
    f_safe = np.maximum(f, 1e-3)
    hp = 1.0 / (1.0 + (max(lo, 1.0) / f_safe) ** (2.0 * order))
    lp = 1.0 / (1.0 + (f_safe / max(hi, 2.0)) ** (2.0 * order))
    H = hp * lp
    H[0] = 0.0
    if x.ndim == 1:
        return np.fft.irfft(np.fft.rfft(x) * H, n)
    return np.stack([np.fft.irfft(np.fft.rfft(x[:, ch]) * H, n) for ch in range(x.shape[1])], axis=1)


def circular_reverb(x, seed=900, rt60=2.2, wet=0.35, damp=2600.0):
    """Reverb tich chap tuan hoan stereo de duoi vang vong lai muot ma qua diem loop."""
    x = np.asarray(x, dtype=np.float64)
    n = x.shape[0]
    if x.ndim == 1:
        x = np.stack([x, x], axis=1)
    rng = np.random.default_rng(seed)
    ir_len = min(n, int(rt60 * SR * 1.15))
    tt = np.arange(ir_len, dtype=np.float64) / SR
    decay = np.exp(-6.907755 * tt / max(rt60, 0.1))
    # attack mem 8ms de khong bi go kim loai
    att = np.clip(tt / 0.008, 0.0, 1.0)
    ir = np.zeros((n, 2), dtype=np.float64)
    for ch in range(2):
        tail = rng.normal(0.0, 1.0, ir_len) * decay * att
        ir[:ir_len, ch] = tail
    # mot vai phan xa som (18-65 ms)
    for d_ms, g, pan in [(19.0, 0.42, 0.30), (31.0, 0.34, 0.72), (46.0, 0.28, 0.42), (61.0, 0.22, 0.65)]:
        idx = int(d_ms * 0.001 * SR)
        if idx < n:
            ir[idx, 0] += g * np.cos(pan * np.pi * 0.5) * 2.2
            ir[idx, 1] += g * np.sin(pan * np.pi * 0.5) * 2.2
    ir = lowpass_fft(ir, damp, order=1.8)
    # chuan hoa nang luong IR theo RMS tuong duong dry
    ir_norm = np.sqrt(np.mean(np.sum(ir * ir, axis=0))) + 1e-9
    ir = ir / ir_norm
    rev = np.zeros_like(x)
    for ch in range(2):
        X = np.fft.rfft(x[:, ch])
        H = np.fft.rfft(ir[:, ch])
        rev[:, ch] = np.fft.irfft(X * H, n)
    return (1.0 - wet) * x + wet * rev


def save(name, x, peak=0.85):
    x = np.asarray(x, dtype=np.float64)
    if x.ndim == 1:
        channels = 1
    elif x.ndim == 2 and x.shape[1] == 2:
        channels = 2
    else:
        raise ValueError(f"Unsupported audio shape for {name}: {x.shape}")
    m = np.max(np.abs(x))
    if m > 1e-9:
        x = x / m * peak
    pcm = (np.clip(x, -1.0, 1.0) * 32767.0).astype("<i2")
    if channels == 2:
        raw = pcm.reshape(-1).tobytes()
    else:
        raw = pcm.tobytes()
    path = os.path.join(OUT, name)
    with wave.open(path, "wb") as wf:
        wf.setnchannels(channels)
        wf.setsampwidth(2)
        wf.setframerate(SR)
        wf.writeframes(raw)
    print(f"audio {name} {x.shape[0] / SR:.2f}s {channels}ch")


def env_exp(t, d):
    return np.exp(-t * d)


def _noise_burst(rng, lo_f, hi_f, tau, max_samples=600, min_samples=220):
    """Tao 1 hat mua bang nhieu loc thong dai tat nhanh (KHONG dung song sin)."""
    L = int(np.clip(tau * 6.5 * SR, min_samples, max_samples))
    tt = np.arange(L, dtype=np.float64) / SR
    raw = rng.normal(0.0, 1.0, L)
    # attack cuc nhanh 1-5 mau + tat ham mu tu nhien
    att_n = int(rng.integers(2, 7))
    env = np.exp(-tt / tau)
    env[:att_n] *= np.linspace(0.0, 1.0, att_n)
    b = raw * env
    # loc thong dai FFT cho tung hat mua
    f_lo = rng.uniform(lo_f, lo_f + 0.45 * (hi_f - lo_f))
    f_hi = rng.uniform(f_lo + 300.0, hi_f)
    b = bandpass_fft(b, f_lo, f_hi, order=1.8)
    # cua so nho de tranh click o cuoi burst
    fade = min(24, L // 4)
    b[-fade:] *= np.linspace(1.0, 0.0, fade)
    b[:2] *= np.array([0.0, 0.5])
    peak = np.max(np.abs(b)) + 1e-9
    return b / peak


def rain(dur=16.0, seed=1, indoor=False, with_rumble=False):
    t, n = tvec(dur)
    rng = np.random.default_rng(seed + 10)

    # Troi bien thien nhe tu nhien theo nhieu chu ky nguyen (khong bom sin don dieu)
    drift = np.ones(n, dtype=np.float64)
    for mult, amp in [(1, 0.036), (2, 0.024), (3, 0.015)]:
        drift += amp * np.sin(2.0 * np.pi * mult * t / dur + rng.uniform(0.0, 2.0 * np.pi))

    if indoor:
        # Tieng mua ngoai cua so nghe tu ben trong phong tro: ro hat, diu am, khong bi um hay re
        sheet = (
            0.58 * pn_stereo(n, 240, 4200, seed, slope=0.72, soft=0.35, width=0.58)
            + 0.19 * pn_stereo(n, 85, 520, seed + 1, slope=1.05, soft=0.35, width=0.34)
        )
        sheet = lowpass_fft(sheet, 3600.0, order=1.9)
        sheet *= drift[:, None]

        # Hat mua roi li ti ro rang hon (nhieu loc thong dai, khong dung song sin)
        drops = np.zeros((n, 2), dtype=np.float64)
        n_drops = int(dur * 95)
        for _ in range(n_drops):
            i = int(rng.integers(0, n))
            tau = rng.uniform(0.0010, 0.0038)
            b = _noise_burst(rng, 950.0, 4100.0, tau, max_samples=560, min_samples=180)
            amp = rng.uniform(0.06, 0.22)
            pan = rng.uniform(0.22, 0.80)
            idx = (i + np.arange(len(b))) % n
            drops[idx, 0] += b * amp * np.cos(pan * np.pi * 0.5)
            drops[idx, 1] += b * amp * np.sin(pan * np.pi * 0.5)
        drops = lowpass_fft(drops, 4100.0, order=1.8)

        # Vai giot mua rot len cua kinh / mai ton (nghe tu nhien, tach bach voi tieng bass nhac nen)
        taps = np.zeros((n, 2), dtype=np.float64)
        n_taps = int(dur * 9)
        for _ in range(n_taps):
            i = int(rng.integers(0, n))
            tau = rng.uniform(0.0024, 0.0058)
            b = _noise_burst(rng, 480.0, 1750.0, tau, max_samples=950, min_samples=320)
            amp = rng.uniform(0.08, 0.22)
            pan = rng.uniform(0.32, 0.85)  # lech nhe ve phia cua so
            idx = (i + np.arange(len(b))) % n
            taps[idx, 0] += b * amp * np.cos(pan * np.pi * 0.5)
            taps[idx, 1] += b * amp * np.sin(pan * np.pi * 0.5)

        y = sheet + 1.05 * drops + 0.65 * taps
    else:
        # Mua ngoai troi: thoang, ro hat mua hon, giam tieng am duc
        sheet = (
            0.58 * pn_stereo(n, 260, 6200, seed, slope=0.62, soft=0.32, width=0.64)
            + 0.20 * pn_stereo(n, 95, 780, seed + 1, slope=0.95, soft=0.32, width=0.38)
        )
        sheet *= drift[:, None]

        drops = np.zeros((n, 2), dtype=np.float64)
        n_drops = int(dur * 105)
        for _ in range(n_drops):
            i = int(rng.integers(0, n))
            tau = rng.uniform(0.0009, 0.0034)
            b = _noise_burst(rng, 1150.0, 6200.0, tau, max_samples=520, min_samples=180)
            amp = rng.uniform(0.07, 0.24)
            pan = rng.uniform(0.18, 0.82)
            idx = (i + np.arange(len(b))) % n
            drops[idx, 0] += b * amp * np.cos(pan * np.pi * 0.5)
            drops[idx, 1] += b * amp * np.sin(pan * np.pi * 0.5)

        y = sheet + 1.15 * drops

    if with_rumble:
        rumble_drift = 0.92 + 0.08 * np.sin(2.0 * np.pi * t / dur + 1.1)
        rumble = pn_stereo(n, 70, 210, seed + 5, slope=1.25, soft=0.4, width=0.28)
        y = y + 0.09 * rumble * rumble_drift[:, None]

    # Lam mem dinh nhe, loc bo sub-bass duc de khong de len nhac nen
    y = np.tanh(y * 1.15) / 1.08
    y -= np.mean(y, axis=0, keepdims=True)
    y = bandpass_fft(y, 90.0 if indoor else 100.0, 3850.0 if indoor else 7200.0, order=1.9)
    return y


def fan(dur=6.0):
    t, n = tvec(dur)
    air = pn_stereo(n, 95, 720, 21, slope=1.05, soft=0.35, width=0.25)
    mod = 0.92 + 0.08 * np.sin(2.0 * np.pi * 16.0 * t)
    whisper = 0.08 * pn_stereo(n, 700, 1900, 22, slope=0.90, soft=0.35, width=0.20)
    hum = (0.035 * np.sin(2.0 * np.pi * 50.0 * t) + 0.018 * np.sin(2.0 * np.pi * 100.0 * t))[:, None]
    y = air * mod[:, None] + whisper + hum
    y = lowpass_fft(y, 2200.0, order=2.2)
    y -= np.mean(y, axis=0, keepdims=True)
    return y


def city_traffic(dur=22.0):
    """Tieng xe co ngoai duong xa vong vao phong tro dem mua (loop stereo 22s)."""
    t, n = tvec(dur)
    rng = np.random.default_rng(305)
    # Nen pho dem am uot rat nho o xa
    y = 0.16 * pn_stereo(n, 55, 320, 306, slope=1.25, soft=0.4, width=0.35)
    # 4 luot xe may / o to luot qua mat duong uot o xa (vong tron modulo n)
    passes = [
        (2.5, 4.4, 0.22, 0.78, 92.0, 1.0, 0.42),   # xe may xa trai -> phai
        (8.4, 5.6, 0.76, 0.24, 62.0, 0.65, 0.55),  # o to duong uot phai -> trai
        (14.6, 4.0, 0.28, 0.72, 108.0, 1.1, 0.36), # xe tay ga xa
        (19.2, 5.2, 0.70, 0.30, 54.0, 0.55, 0.48), # xe tai nho / o to xa
    ]
    for t_center, span, p0, p1, f_eng, eng_amt, amp in passes:
        L = int(span * SR)
        tt = np.linspace(-0.5 * span, 0.5 * span, L, dtype=np.float64)
        # Bao hinh muot (raised cosine ^ 1.8) de khong co diem cat
        u = (tt + 0.5 * span) / span
        env = (np.sin(np.pi * np.clip(u, 0.0, 1.0)) ** 1.8)
        # Hieu ung Doppler nhe khi xe di ngang qua
        doppler = 1.0 - 0.075 * np.tanh(tt * 1.1)
        f_inst = f_eng * doppler
        ph = 2.0 * np.pi * np.cumsum(f_inst) / SR
        # Tieng lop xe tren mat duong uot
        tire = bandpass_fft(rng.normal(0.0, 1.0, L), 240.0, 1850.0, order=1.6)
        tire /= (np.max(np.abs(tire)) + 1e-9)
        # Tieng dong co xa bi can tuong/hem
        eng = (
            0.65 * np.sin(ph)
            + 0.35 * np.sin(2.0 * ph + 0.6)
            + 0.16 * np.sin(3.0 * ph + 1.1)
        )
        sig = (0.76 * tire + 0.26 * eng_amt * eng) * env * amp
        sig = lowpass_fft(sig, 1450.0, order=2.0)
        pan = p0 + (p1 - p0) * u
        i0 = int(round((t_center - 0.5 * span) * SR)) % n
        idx = (i0 + np.arange(L)) % n
        y[idx, 0] += sig * np.cos(pan * np.pi * 0.5)
        y[idx, 1] += sig * np.sin(pan * np.pi * 0.5)

    y = bandpass_fft(y, 55.0, 1550.0, order=2.0)
    y -= np.mean(y, axis=0, keepdims=True)
    return y


def _mtof(midi):
    return 440.0 * (2.0 ** ((midi - 69.0) / 12.0))


def _add_felt_piano_note(buf, start_sec, midi, vel, note_dur, rng):
    """Tong hop 1 not piano felt am ap, mem mai, vong lai tuan hoan."""
    n = buf.shape[0]
    f0 = _mtof(midi)
    L = min(n, int(note_dur * SR))
    tt = np.arange(L, dtype=np.float64) / SR
    sig = np.zeros(L, dtype=np.float64)

    # 2 day dan lech nhe +/- 0.6 cent cho do sau tu nhien
    detunes = [2.0 ** (-0.6 / 1200.0), 2.0 ** (0.6 / 1200.0)]
    harm_amps = [1.0, 0.34, 0.14, 0.062, 0.026, 0.012, 0.006]
    base_tau = 3.2 * ((261.63 / max(f0, 70.0)) ** 0.38)

    for dt in detunes:
        ph0 = rng.uniform(0.0, 2.0 * np.pi)
        for k, a in enumerate(harm_amps, start=1):
            fk = f0 * dt * k * np.sqrt(1.0 + 0.00018 * k * k)
            if fk > 4200.0:
                break
            tau_k = base_tau / (1.0 + 0.55 * ((k - 1) ** 1.35))
            # 2 giai doan tat dan tu nhien cua day dan piano
            dec = 0.72 * np.exp(-tt / tau_k) + 0.28 * np.exp(-tt / (tau_k * 2.1))
            bright = a * (0.85 + 0.35 * vel if k > 1 else 1.0)
            sig += bright * dec * np.sin(2.0 * np.pi * fk * tt + ph0 * k)

    sig *= 0.5
    # attack mem 12ms (tieng bua boc ni / felt)
    att = 0.5 * (1.0 - np.cos(np.pi * np.clip(tt / 0.012, 0.0, 1.0)))
    sig *= att

    # tieng bua go felt nhe o dau not
    thump_n = min(L, int(0.03 * SR))
    th_t = tt[:thump_n]
    thump = lowpass_fft(rng.normal(0.0, 1.0, thump_n) * np.exp(-th_t / 0.008), 880.0, order=2.0)
    sig[:thump_n] += thump * (0.045 * vel)

    # fade cuoi cua mang de khong bi cat dot ngot
    tail_fade = min(int(0.18 * SR), L // 4)
    sig[-tail_fade:] *= 0.5 * (1.0 + np.cos(np.pi * np.linspace(0.0, 1.0, tail_fade)))

    pan = float(np.clip(0.5 + (midi - 60.0) * 0.012, 0.30, 0.70))
    gl = vel * np.cos(pan * np.pi * 0.5)
    gr = vel * np.sin(pan * np.pi * 0.5)
    i0 = int(round(start_sec * SR)) % n
    idx = (i0 + np.arange(L)) % n
    buf[idx, 0] += sig * gl
    buf[idx, 1] += sig * gr


def _circular_chord_window(t, dur, start, end, fade):
    """Cua so muot vong tron theo modulo dur (ho tro hop am vuot qua ranh gioi loop)."""
    center = 0.5 * (start + end)
    half = 0.5 * (end - start)
    d = np.abs((t - center + 0.5 * dur) % dur - 0.5 * dur)
    w = np.zeros_like(t)
    w[d <= half] = 1.0
    edge = (d > half) & (d < half + fade)
    w[edge] = 0.5 * (1.0 + np.cos(np.pi * (d[edge] - half) / fade))
    return w


def room_bgm(dur=32.0):
    """Nhac nen phong tro dem khuya (Dm, 60 BPM, 8 nhip/32s, loop lien mach)."""
    t, n = tvec(dur)
    rng = np.random.default_rng(777)

    # 1. Warm Felt Piano (buon, co don, thoang hoi kich tinh tam ly)
    piano = np.zeros((n, 2), dtype=np.float64)
    notes = [
        # Bar 1 (Dm9: 0-4s)
        (0.00, 38, 0.33, 8.5), (1.02, 45, 0.23, 7.0), (2.01, 52, 0.25, 6.5),
        (0.50, 69, 0.40, 7.0), (2.52, 65, 0.33, 6.5),
        # Bar 2 (Dm9: 4-8s)
        (4.01, 38, 0.27, 7.5), (5.50, 50, 0.21, 6.5),
        (4.50, 64, 0.37, 6.5), (6.02, 62, 0.34, 6.0), (7.20, 64, 0.24, 5.5),
        # Bar 3 (Bbmaj7: 8-12s)
        (8.00, 34, 0.33, 8.5), (9.03, 41, 0.23, 7.0), (10.01, 46, 0.23, 6.5),
        (8.50, 65, 0.39, 7.0), (10.50, 62, 0.31, 6.5),
        # Bar 4 (Bbmaj7: 12-16s)
        (12.01, 34, 0.25, 7.5), (13.48, 45, 0.21, 6.5),
        (12.50, 69, 0.33, 6.5), (14.20, 67, 0.29, 6.0), (15.10, 65, 0.23, 5.5),
        # Bar 5 (Gm7: 16-20s)
        (16.00, 31, 0.33, 8.5), (17.02, 38, 0.23, 7.0), (18.00, 43, 0.23, 6.5),
        (16.50, 62, 0.37, 7.0), (18.52, 58, 0.31, 6.5),
        # Bar 6 (Gm7: 20-24s)
        (20.01, 31, 0.25, 7.5), (21.50, 41, 0.21, 6.5),
        (20.52, 65, 0.33, 6.5), (22.00, 62, 0.29, 6.0), (23.15, 60, 0.23, 5.5),
        # Bar 7 (Asus4: 24-28s)
        (24.00, 33, 0.33, 8.5), (25.02, 40, 0.23, 7.0), (26.00, 45, 0.23, 6.5),
        (24.52, 62, 0.35, 6.5), (26.20, 64, 0.36, 6.5),
        # Bar 8 (A7 -> Dm9: 28-32s)
        (28.00, 33, 0.28, 7.5), (29.50, 43, 0.21, 6.0), (30.80, 45, 0.19, 5.5),
        (28.50, 61, 0.32, 6.5), (30.10, 64, 0.26, 6.0), (31.10, 67, 0.20, 5.0),
    ]
    for start_s, midi, vel, nd in notes:
        _add_felt_piano_note(piano, start_s, midi, vel, nd, rng)

    # 2. Dark Warm Ambient Pad + Deep Soft Bass (crossfade vong tron)
    pad = np.zeros((n, 2), dtype=np.float64)
    bass = np.zeros((n, 2), dtype=np.float64)
    chords = [
        (0.0, 8.0, 38, [50, 57, 64, 65]),   # Dm9
        (8.0, 16.0, 34, [46, 53, 57, 62]),  # Bbmaj7
        (16.0, 24.0, 31, [43, 50, 53, 58]), # Gm7
        (24.0, 28.0, 33, [45, 52, 55, 62]), # Asus4
        (28.0, 32.0, 33, [45, 52, 55, 61]), # A7
    ]
    swell = 0.86 + 0.14 * np.sin(2.0 * np.pi * 2.0 * t / dur - 0.6)
    for start_s, end_s, bass_midi, pad_midis in chords:
        w = _circular_chord_window(t, dur, start_s, end_s, fade=1.8)
        # Bass am sau, tron
        fb = _mtof(bass_midi)
        b_sig = (
            0.85 * np.sin(2.0 * np.pi * fb * t)
            + 0.18 * np.sin(2.0 * np.pi * 2.0 * fb * t + 0.3)
        ) * w
        bass[:, 0] += b_sig * 0.707
        bass[:, 1] += b_sig * 0.707

        # Pad voi chorus lech nhe
        for idx_n, m in enumerate(pad_midis):
            fm = _mtof(m)
            for ch, det_c in [(0, -4.5), (1, +4.5)]:
                fdet = fm * (2.0 ** (det_c / 1200.0))
                ph = 1.3 * idx_n + ch * 1.9
                voice = (
                    0.70 * np.sin(2.0 * np.pi * fdet * t + ph)
                    + 0.22 * np.sin(2.0 * np.pi * 2.0 * fdet * t + ph * 0.7)
                    + 0.08 * np.sin(2.0 * np.pi * 3.0 * fdet * t + ph * 1.3)
                )
                pad[:, ch] += voice * w * 0.14

    pad = lowpass_fft(pad, 620.0, order=2.4) * swell[:, None]
    bass = lowpass_fft(bass, 210.0, order=2.4)

    # Hoa tron: piano noi bat diu, pad om phia sau, bass am ap
    mix_dry = piano * 0.92 + pad * 0.85
    wet_bus = circular_reverb(mix_dry, seed=912, rt60=2.8, wet=0.38, damp=2200.0)
    y = wet_bus + bass * 0.28

    # Mastering diu am, khong choi, loai bo DC
    y = lowpass_fft(y, 4100.0, order=2.0)
    y = np.tanh(y * 1.15)
    y -= np.mean(y, axis=0, keepdims=True)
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

def scare_sting(dur=2.8):
    """Tieng hu doa: dan thet rit len + thot giat minh + dap tram (dung cho man hù ong gia)."""
    t, n = tvec(dur)
    rng = np.random.default_rng(211)
    y = np.zeros(n)
    # sub drop 64 -> 34 Hz, tat nhanh
    f_sub = 34.0 + 30.0 * np.exp(-t * 5.0)
    ph_sub = 2 * np.pi * np.cumsum(f_sub) / SR
    y += 1.25 * np.sin(ph_sub) * np.exp(-t * 3.0)
    # cum day dan thet lech nhau, vibrato nhanh, cao dan len
    vib = 1.0 + 0.012 * np.sin(2 * np.pi * 8.5 * t) + 0.018 * t
    for f0, g, d in [(1244.5, 0.55, 1.25), (1318.5, 0.50, 1.45), (1864.7, 0.42, 1.05), (1975.5, 0.36, 1.6),
                     (2794.0, 0.20, 2.1), (932.3, 0.45, 0.85)]:
        f_det = f0 * (1.0 + 0.006 * rng.normal())
        ph = 2 * np.pi * np.cumsum(f_det * vib) / SR
        saw = np.zeros(n)
        for k in range(1, 9):
            saw += np.sin(k * ph + rng.uniform(0, 6.28)) / k
        env = np.clip(t / 0.012, 0, 1) * np.exp(-np.maximum(t - 0.02, 0.0) * d * 0.95)
        y += g * 0.35 * saw * env
    # tieng rít / xé gio cao
    sh = pn(n, 1600, 5200, 212, slope=0.4) * (0.55 + 0.45 * np.sin(2 * np.pi * 11.0 * t))
    y += 0.55 * sh * np.clip(t / 0.008, 0, 1) * np.exp(-np.maximum(t - 0.05, 0.0) * 2.6)
    # tieng thot / gap gap kinh hoang (formant noise)
    gas = pn(n, 520, 1500, 213, slope=0.5)
    genv = np.exp(-((t - 0.10) / 0.09) ** 2) * 0.9 + np.exp(-((t - 0.42) / 0.16) ** 2) * 0.6
    y += 0.6 * gas * genv
    # dap tram uyt
    y += 0.9 * pn(n, 25, 110, 214, slope=1.0) * np.exp(-t * 9.0)
    W = np.fft.rfft(y)
    fr = np.fft.rfftfreq(n, 1.0 / SR)
    y = np.fft.irfft(W / (1.0 + (fr / 6500.0) ** 4), n)
    return np.tanh(y * 0.95)

def breath(dur=3.6):
    """Nhip tho kho khe, rat nhe cua nguoi gia (loop): hit vao - tha ra, 2 nhip / vong."""
    t, n = tvec(dur)
    y = np.zeros(n)
    for s0 in (0.0, 1.8):
        tt = t - s0
        inh = np.exp(-((tt - 0.42) / 0.30) ** 2) * (tt > 0.0)
        exh = np.exp(-((tt - 1.15) / 0.42) ** 2) * (tt > 0.5)
        rasp_i = 0.6 + 0.4 * np.sin(2 * np.pi * 31.0 * tt)
        rasp_e = 0.6 + 0.4 * np.sin(2 * np.pi * 24.0 * tt + 1.0)
        y += pn(n, 700, 2200, 221 + int(s0 * 10), slope=0.7) * inh * rasp_i * 0.75
        y += pn(n, 380, 1200, 222 + int(s0 * 10), slope=0.8) * exh * rasp_e * 0.6
        y += 0.25 * pn(n, 120, 420, 223, slope=1.0) * (inh + exh) * (0.6 + 0.4 * np.sin(2 * np.pi * 17.0 * tt))
    y *= np.clip(t / 0.05, 0, 1) * np.clip((dur - t) / 0.08, 0, 1)
    return y

def gasp(dur=0.9):
    """Tieng hit manh / thot hong khi giat minh."""
    t, n = tvec(dur)
    env = np.exp(-((t - 0.16) / 0.11) ** 2) + 0.5 * np.exp(-((t - 0.5) / 0.16) ** 2)
    y = pn(n, 600, 2600, 231, slope=0.6) * env * (0.6 + 0.4 * np.sin(2 * np.pi * 29.0 * t))
    y += 0.35 * pn(n, 150, 520, 232, slope=1.0) * env
    return y



def neck_crack(dur=0.95):
    """Tieng be cot / khop xuong ran rot tung don (canh hu ong gia quay dau)."""
    t, n = tvec(dur)
    y = np.zeros(n)
    # (thoi diem, do to, thoi gian tat, tan thap, tan cao)
    bursts = [(0.02, 1.0, 0.035, 1400, 4200), (0.17, 0.55, 0.030, 900, 3000), (0.27, 0.80, 0.040, 1000, 3600),
              (0.42, 0.50, 0.030, 800, 2600), (0.55, 1.0, 0.050, 1200, 4600), (0.72, 0.9, 0.070, 700, 3400)]
    for i, (t0, g, tau, lo, hi) in enumerate(bursts):
        tt = np.maximum(t - t0, 0.0)
        env = np.where(t >= t0, np.clip(tt / 0.002, 0, 1) * np.exp(-tt / tau), 0.0)
        crack = pn(n, lo, hi, 242 + i, slope=0.3) * env
        fpop = 150.0 * np.exp(-tt * 20.0) + 55.0
        pop = np.sin(2 * np.pi * np.cumsum(fpop) / SR) * env * 0.6
        y += g * (crack + pop)
    # tieng nhay nhot uot o giua (mo mem 150-420 Hz)
    y += 0.45 * pn(n, 140, 420, 250, slope=0.9) * np.exp(-((t - 0.56) / 0.08) ** 2)
    return np.tanh(y * 1.15)

def drone(dur=8.0):
    """Am nen rung kinh di (loop): tram dap cham + cum am cao lech nhau + tieng thi tham."""
    t, n = tvec(dur)
    cyc = lambda f: round(f * dur) / dur      # so chu ky nguyen -> lap lai muot
    y = np.zeros(n)
    for i, f in enumerate([41.0, 43.2, 55.0, 58.3]):
        lfo = 0.75 + 0.25 * np.sin(2 * np.pi * cyc(0.37 + 0.29 * i) * t + i * 1.7)
        y += (0.55 / (1.0 + i * 0.6)) * np.sin(2 * np.pi * cyc(f) * t) * lfo
    for j, (f, g, bf) in enumerate([(932.0, 0.11, 0.37), (988.0, 0.10, 0.5), (1318.0, 0.08, 0.75), (1327.0, 0.07, 0.62)]):
        trem = 0.55 + 0.45 * np.sin(2 * np.pi * cyc(bf) * t + j)
        whine = np.sin(2 * np.pi * cyc(f) * t + 0.6 * np.sin(2 * np.pi * cyc(4.7) * t))
        y += g * whine * trem
    wh = pn(n, 1400, 3600, 261, slope=0.5) * (0.5 + 0.5 * np.sin(2 * np.pi * cyc(2.75) * t))
    wh += 0.5 * pn(n, 2500, 6000, 262, slope=0.4) * (0.5 + 0.5 * np.sin(2 * np.pi * cyc(4.25) * t + 1.3))
    y += 0.26 * wh
    y += 0.4 * pn(n, 22, 90, 263, slope=1.0) * (0.8 + 0.2 * np.sin(2 * np.pi * cyc(0.5) * t))
    return np.tanh(y * 0.9)

def riser(dur=1.9):
    """Tieng cang len (dau man mat dien -> buoc nhay): rong len, cao dan, cut ngang o cuoi."""
    t, n = tvec(dur)
    u = t / dur
    f = 52.0 * (2.0 ** (u * 2.1))
    ph = 2 * np.pi * np.cumsum(f) / SR
    y = np.zeros(n)
    rng = np.random.default_rng(271)
    for k in range(1, 7):
        y += np.sin(k * ph + rng.uniform(0, 6.28)) / k
    y += 0.5 * np.sin(2.01 * ph) + 0.4 * np.sin(3.99 * ph)
    # tieng rit cao theo
    sh = pn(n, 900, 5200, 272, slope=0.5) * (0.55 + 0.45 * np.sin(2 * np.pi * (5.0 + 14.0 * u) * t))
    env = (u ** 2.3) * np.clip((dur - t) / 0.04, 0, 1)
    y = y * env + 0.7 * sh * (u ** 3.0) * np.clip((dur - t) / 0.04, 0, 1)
    return np.tanh(y * 0.85)

TARGETS = {
    "rain": ("rain.wav", lambda: rain(12.0, seed=1, indoor=False, with_rumble=False), 0.62),
    "city_rain": ("city_rain.wav", lambda: rain(16.0, seed=3, indoor=True, with_rumble=True), 0.58),
    "city_traffic": ("city_traffic.wav", lambda: city_traffic(22.0), 0.48),
    "fan": ("fan.wav", lambda: fan(6.0), 0.45),
    "room_bgm": ("room_bgm.wav", lambda: room_bgm(32.0), 0.62),
    "crickets": ("crickets.wav", lambda: crickets(8.0), 0.7),
    "wind": ("wind.wav", lambda: wind(8.0), 0.6),
    "engine": ("engine.wav", lambda: engine(4.0), 0.75),
    "engine_start": ("engine_start.wav", lambda: engine_start(1.9), 0.8),
    "knock": ("knock.wav", lambda: knock(0.55), 0.9),
    "phone_ring": ("phone_ring.wav", lambda: phone_ring(2.4), 0.6),
    "phone_buzz": ("phone_buzz.wav", lambda: phone_buzz(0.95), 0.65),
    "click": ("click.wav", lambda: click(), 0.6),
    "step1": ("step1.wav", lambda: step(0.22, 61, 60, 380, 30), 0.55),
    "step2": ("step2.wav", lambda: step(0.22, 63, 70, 420, 34), 0.55),
    "step3": ("step3.wav", lambda: step(0.22, 65, 55, 350, 28), 0.55),
    "door_creak": ("door_creak.wav", lambda: door_creak(1.35), 0.5),
    "door_close": ("door_close.wav", lambda: door_close(0.5), 0.7),
    "wheelchair": ("wheelchair.wav", lambda: wheelchair(1.5), 0.5),
    "clock_tick": ("clock_tick.wav", lambda: clock_tick(0.13), 0.75),
    "fluoro_buzz": ("fluoro_buzz.wav", lambda: fluoro_buzz(3.0), 0.45),
    "hospital_tone": ("hospital_tone.wav", lambda: hospital_tone(8.0), 0.6),
    "cough": ("cough.wav", lambda: cough(0.95), 0.5),
    "birds": ("birds.wav", lambda: birds(10.0), 0.5),
    "pen_scratch": ("pen_scratch.wav", lambda: pen_scratch(0.8), 0.4),
    "dust_fall": ("dust_fall.wav", lambda: dust_fall(1.3), 0.5),
    "sting": ("sting.wav", lambda: sting(4.2), 0.6),
    "ink_whoosh": ("ink_whoosh.wav", lambda: ink_whoosh(0.7), 0.5),
    "heartbeat": ("heartbeat.wav", lambda: heartbeat(1.0), 0.7),
    "ui_tick": ("ui_tick.wav", lambda: ui_tick(), 0.5),
    "scare_sting": ("scare_sting.wav", lambda: scare_sting(2.8), 0.95),
    "breath": ("breath.wav", lambda: breath(3.6), 0.55),
    "gasp": ("gasp.wav", lambda: gasp(0.9), 0.7),
    "neck_crack": ("neck_crack.wav", lambda: neck_crack(0.95), 0.85),
    "drone": ("drone.wav", lambda: drone(8.0), 0.8),
    "riser": ("riser.wav", lambda: riser(1.9), 0.85),
}


if __name__ == "__main__":
    chosen = sys.argv[1:] if len(sys.argv) > 1 else list(TARGETS.keys())
    unknown = [k for k in chosen if k not in TARGETS]
    if unknown:
        print("Unknown targets:", ", ".join(unknown), file=sys.stderr)
        sys.exit(1)
    for k in chosen:
        fname, fn, peak = TARGETS[k]
        save(fname, fn(), peak)
    print("DONE audio")
