"""Werewolf howl synthesizer (needs numpy).

Three sounds, built to the design spec:
  power      - power-up howl, 2.7 s, stereo, big open-valley reverb
  transform  - same recipe shortened to 1.2 s, 85% level
  short      - short beast howl, 0.8 s, mono, sawtooth voice with vocal filters

make_wav(kind) returns WAV bytes ready for winsound.PlaySound(..., SND_MEMORY).
Run this file directly to write the three howls to WAV files for listening.
"""
import io
import wave

import numpy as np

SR = 32000
RNG = np.random.default_rng(13)


# ------------------------------------------------------------------ helpers ----
def _t(seconds):
    return np.arange(int(seconds * SR)) / SR


def _curve(t, points):
    """Smooth (cosine-eased) curve through (time, value) points."""
    ts, vs = zip(*points)
    out = np.empty_like(t)
    for (t0, v0), (t1, v1) in zip(points, points[1:]):
        m = (t >= t0) & (t <= t1)
        x = (t[m] - t0) / max(t1 - t0, 1e-9)
        out[m] = v0 + (v1 - v0) * (1 - np.cos(np.pi * x)) / 2
    out[t > ts[-1]] = vs[-1]
    return out


def _phase(freq):
    return 2 * np.pi * np.cumsum(freq) / SR


def _harmonics(phase, freq, levels):
    out = np.zeros_like(phase)
    for k, a in enumerate(levels, start=1):
        out += a * np.sin(k * phase) * (k * freq < SR / 2 - 500)
    return out


def _saw(phase, freq, max_hz=None):
    """Band-limited sawtooth built from harmonics (1/k)."""
    max_hz = max_hz or SR / 2 - 500
    out = np.zeros_like(phase)
    for k in range(1, 60):
        mask = k * freq < max_hz
        if not mask.any():
            break
        out += np.sin(k * phase) / k * mask
    return out


def _band(x, lo=None, hi=None):
    """Brick-wall band filter in the frequency domain."""
    spec = np.fft.rfft(x)
    f = np.fft.rfftfreq(len(x), 1 / SR)
    m = np.ones_like(f)
    if lo is not None:
        m *= f >= lo
    if hi is not None:
        m *= f <= hi
    return np.fft.irfft(spec * m, len(x))


def _soft_lowpass(x, cutoff):
    spec = np.fft.rfft(x)
    f = np.fft.rfftfreq(len(x), 1 / SR)
    return np.fft.irfft(spec / np.sqrt(1 + (f / cutoff) ** 4), len(x))


def _drive(x, amount):
    x = x / (np.max(np.abs(x)) or 1)
    return np.tanh(amount * x) / np.tanh(amount)


def _rms(x):
    return np.sqrt(np.mean(x ** 2)) or 1.0


def _at(x, db, ref=1.0):
    """Scale x so its RMS sits db decibels relative to ref."""
    return x / _rms(x) * ref * 10 ** (db / 20)


def _envelope(n, fade_in, fade_out):
    env = np.ones(n)
    a, r = int(fade_in * SR), int(fade_out * SR)
    env[:a] = np.linspace(0, 1, a)
    env[n - r:] *= 1 - np.linspace(0, 1, r) ** 2.5  # hold volume through the drop
    return env


def _wobble(n, depth, rate=3.0):
    """Slow random drift, about +/-depth."""
    pts = RNG.uniform(-1, 1, int(n / SR * rate) + 3)
    return 1 + depth * np.interp(np.arange(n) / SR * rate, np.arange(len(pts)), pts)


def _reverb(dry, tail, gap, level_db=None, mix=None, hi_cut=None, stereo=False):
    """Convolve with decaying noise. level_db: wet RMS vs dry RMS; mix: wet fraction."""
    n_ir = int(tail * SR)
    t = np.arange(n_ir) / SR
    decay = np.exp(-6.9 * t / tail)  # -60 dB over the tail
    chans = 2 if stereo else 1
    out = []
    for c in range(chans):
        ir = RNG.standard_normal(n_ir) * decay
        if hi_cut:
            ir = _soft_lowpass(ir, hi_cut)
        ir = np.concatenate([np.zeros(int(gap * SR)), ir])
        src = dry[c] if dry.ndim == 2 else dry
        size = len(src) + len(ir)
        wet = np.fft.irfft(np.fft.rfft(src, size) * np.fft.rfft(ir, size), size)
        dry_pad = np.concatenate([src, np.zeros(len(ir))])
        # match total energy, not RMS: the tail is far longer than the howl, so RMS
        # matching would make the reverb carry several times the howl's energy
        wet *= np.sqrt(np.sum(src ** 2) / (np.sum(wet ** 2) or 1))
        if level_db is not None:
            out.append(dry_pad + wet * 10 ** (level_db / 20))
        else:
            out.append((1 - mix) * dry_pad + mix * wet)
    return np.array(out) if stereo else out[0]


# ------------------------------------------------------------------- howls ----
# Mix for the power-up / transform howls. The original spec (overtones 1.0/.62/.46/.33/.22,
# roar -6.3 dB, octave -9.8 dB, sharp copy -9.9 dB) sounded like an engine, not a howl,
# so the voice now leads with a near-pure tone and the beast layers sit underneath.
VOICE_LEVELS = [1.0, 0.30, 0.12, 0.06, 0.03]
VOICE_DRIVE = 0.6     # distortion amount (higher = grittier)
OCTAVE_DB = -16.0
ROAR_DB = -18.0
SHARP_DB = -12.0

def _big_howl(length, fall, hold_end_hz, level):
    """Power-up recipe; the transform howl is the same thing shortened."""
    t = _t(length)
    n = len(t)
    f0 = _curve(t, [(0, 335), (0.33, 540), (length - fall, hold_end_hz), (length, 430)])
    vib = np.where(t > 0.33, 10 * np.sin(2 * np.pi * 5.6 * t), 0.0)
    f0 = (f0 + vib) * _wobble(n, 0.004)

    levels = VOICE_LEVELS
    voice = _drive(_harmonics(_phase(f0), f0, levels), VOICE_DRIVE)
    voice += 0.05 * _band(RNG.standard_normal(n), 900, 3200) / 0.3

    f_sharp = f0 * 2 ** (13 / 1200)
    sharp = _drive(_harmonics(_phase(f_sharp), f_sharp, levels), VOICE_DRIVE)
    d = int(0.007 * SR)
    sharp_right = np.concatenate([np.zeros(d), sharp[:-d]])

    f_oct = f0 / 2
    octave = _drive(_harmonics(_phase(f_oct), f_oct, levels), VOICE_DRIVE)

    roar_f = 80 + (f0 - 335) / (565 - 335) * 35  # 80-115 Hz, following the howl
    roar = _saw(_phase(roar_f), roar_f, 1400) * (0.55 + 0.45 * np.sin(2 * np.pi * 27 * t))
    roar = _band(_drive(roar, 3.0), None, 1400)
    grit = _band(RNG.standard_normal(n), 70, 260)

    ref = 1.0
    main = _at(voice, -2.4, ref)
    body = _at(octave, OCTAVE_DB, ref) + _at(roar, ROAR_DB, ref) + _at(grit, -33, ref)
    left = main + body
    right = main + body + _at(sharp_right, SHARP_DB, ref)
    env = _envelope(n, 0.040, 0.550)
    dry = np.array([left * env, right * env]) * level
    return _reverb(dry, tail=3.8, gap=0.030, level_db=-6.0, hi_cut=5200, stereo=True)


def power_howl():
    return _big_howl(2.7, 0.65, 565, 1.0)


def transform_howl():
    return _big_howl(1.2, 0.35, 560, 0.85)


def short_howl():
    length = 0.8
    t = _t(length)
    n = len(t)
    f0 = np.interp(t, [0, 0.35, length], [300, 450, 280])
    f0 *= 1 + 0.012 * np.sin(2 * np.pi * 6 * t)
    src = _saw(_phase(f0), f0) + 0.4 * _saw(_phase(f0 / 2), f0 / 2)
    src += 0.03 * RNG.standard_normal(n)
    shaped = (_band(src, 280, 420) + 0.5 * _band(src, 760, 980) + 0.12 * _band(src, 2300, 2700))
    shaped = _band(_drive(shaped, 2.5), 150, None)
    dry = shaped * _envelope(n, 0.080, 0.500)
    return _reverb(dry, tail=2.4, gap=0.020, mix=0.24)


SOUNDS = {"power": power_howl, "transform": transform_howl, "short": short_howl}


def make_wav(kind):
    audio = SOUNDS[kind]()
    if audio.ndim == 1:
        audio = np.array([audio, audio])
    audio = audio / np.max(np.abs(audio)) * 0.9
    pcm = (audio.T * 32767).astype("<i2").tobytes()
    buf = io.BytesIO()
    with wave.open(buf, "wb") as w:
        w.setnchannels(2)
        w.setsampwidth(2)
        w.setframerate(SR)
        w.writeframes(pcm)
    return buf.getvalue()


if __name__ == "__main__":
    import os
    out = os.path.join(os.path.dirname(os.path.abspath(__file__)), "assets", "sounds")
    os.makedirs(out, exist_ok=True)
    for name in SOUNDS:
        path = os.path.join(out, f"howl_{name}.wav")
        with open(path, "wb") as f:
            f.write(make_wav(name))
        print("wrote", path)
