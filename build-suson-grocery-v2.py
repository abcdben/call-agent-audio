#!/usr/bin/env python3
"""Builds suson-grocery-store-v2.wav: Suson Wong's grocery store / produce aisle background loop.

Everything in it is a real recording from Freesound, all CC0 1.0 (public domain dedication).
Nothing is synthesized except a short room tail used to push the checkout sounds, the PA and
the receipt printer "across the store".

What it is: a quiet bed (a real supermarket, plus a second supermarket full of people for a
low murmur of shoppers) with a handful of separate real events laid over it at irregular
spacing: produce bags rustling, a shopping cart rolling past, crates being set down, a few
scanner beeps from a checkout across the store, a PA chime with a muffled announcement, and a
receipt printer. No music. No words you can make out.

Needs: python3 with numpy and scipy, and macOS `afconvert` (to decode the MP3 previews).
Run:   python3 build-suson-grocery-v2.py            (downloads sources into ./suson-src)
Output: suson-grocery-store-v2.wav (mono 44.1 kHz 16-bit, 80 s seamless loop, -32.0 dBFS RMS)

To change the balance edit EVENTS (the last number on each line is how many dB the event's
loudest moment sits above the bed, measured in the phone band) or TARGET_RMS_DB, and publish
under a new file name: Vapi caches background audio by URL.
"""
import os, subprocess, sys, urllib.request, wave
from math import gcd

import numpy as np
from scipy import signal

R = 44100
LOOP_S = 80.0
TARGET_RMS_DB = -32.0
OUT = "suson-grocery-store-v2.wav"
STORE_BEEP_CUT_DB = float(os.environ.get("BEEPCUT", 14))
MURMUR_OVER_STORE_DB = float(os.environ.get("MUR", -2))
LEVEL_OUT = float(os.environ.get("LEV", 0.35))
SRC_DIR = os.environ.get("SUSON_SRC", "suson-src")

# Freesound id -> (MP3 preview URL, title, author). All CC0 1.0.
SOURCES = {
    "370969": ("https://cdn.freesound.org/previews/370/370969_5835751-hq.mp3", "supermarket ambience", "waweee"),
    "617520": ("https://cdn.freesound.org/previews/617/617520_2639035-hq.mp3", "Supermarket Ambience", "neilraouf"),
    "434885": ("https://cdn.freesound.org/previews/434/434885_5884135-hq.mp3", "Shopping Cart 01", "Sonicorchestra"),
    "365520": ("https://cdn.freesound.org/previews/365/365520_5407590-hq.mp3", "Plastic bags rustling", "Caitlin_100"),
    "531073": ("https://cdn.freesound.org/previews/531/531073_1138214-hq.mp3", "Plastic Grocery Bag Foley", "UnplugTheFridge"),
    "637634": ("https://cdn.freesound.org/previews/637/637634_612689-hq.mp3", "kitchen restaurant plastic crates handling stack", "kyles"),
    "238428": ("https://cdn.freesound.org/previews/238/238428_1088850-hq.mp3", "Store Public Addess Chimes2", "nigelcoop"),
    "421858": ("https://cdn.freesound.org/previews/421/421858_37303-hq.mp3", "Supermarket Ambience", "rocketchicken"),
    "210094": ("https://cdn.freesound.org/previews/210/210094_3844637-hq.mp3", "Receipt printer at checkout", "Soundscape_Leuphana"),
}
UA = {"User-Agent": "Mozilla/5.0 (Macintosh; Intel Mac OS X 10_15_7) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/126 Safari/537.36"}


# ---------- helpers ----------
def source(sid):
    os.makedirs(SRC_DIR, exist_ok=True)
    mp3, wav = f"{SRC_DIR}/{sid}.mp3", f"{SRC_DIR}/{sid}.wav"
    if not os.path.exists(wav):
        if not os.path.exists(mp3) or os.path.getsize(mp3) == 0:
            data = urllib.request.urlopen(urllib.request.Request(SOURCES[sid][0], headers=UA), timeout=300).read()
            open(mp3, "wb").write(data)
        subprocess.run(["afconvert", "-f", "WAVE", "-d", f"LEI16@{R}", "-c", "1", mp3, wav], check=True)
    w = wave.open(wav)
    assert w.getframerate() == R and w.getnchannels() == 1
    return np.frombuffer(w.readframes(w.getnframes()), dtype="<i2").astype(np.float64) / 32768


def cut(sid, t0, t1):
    return source(sid)[int(t0 * R):int(t1 * R)].copy()


def filt(a, lo=None, hi=None, order=4):
    if lo and hi:
        sos = signal.butter(order, [lo, hi], btype="band", fs=R, output="sos")
    elif lo:
        sos = signal.butter(order, lo, btype="high", fs=R, output="sos")
    else:
        sos = signal.butter(order, hi, btype="low", fs=R, output="sos")
    return signal.sosfiltfilt(sos, a)


def notch(a, f, depth_db, q=8):
    """Turns a narrow band down by depth_db (used to thin out a recording's own scanner beeps)."""
    band = signal.sosfiltfilt(signal.butter(2, [f * (1 - 0.5 / q), f * (1 + 0.5 / q)], btype="band", fs=R, output="sos"), a)
    return a - band * (1 - 10 ** (-depth_db / 20))


def fade(a, fin, fout):
    a = a.copy()
    i, o = int(fin * R), int(fout * R)
    if i:
        a[:i] *= 0.5 - 0.5 * np.cos(np.pi * np.arange(i) / i)
    if o:
        a[-o:] *= 0.5 + 0.5 * np.cos(np.pi * np.arange(o) / o)
    return a


def xfade_join(a, b, xf):
    """a then b, overlapping by xf seconds with an equal-power crossfade."""
    n = int(xf * R)
    t = np.linspace(0, np.pi / 2, n)
    mid = a[-n:] * np.cos(t) + b[:n] * np.sin(t)
    return np.concatenate([a[:-n], mid, b[n:]])


def seamless(a, n, xf):
    """First n samples of a, with its end crossfaded into its start so it loops without a seam."""
    k = int(xf * R)
    assert len(a) >= n + k
    t = np.linspace(0, np.pi / 2, k)
    out = a[:n].copy()
    out[:k] = a[:k] * np.sin(t) + a[n:n + k] * np.cos(t)
    return out


def db(x):
    return 20 * np.log10(np.maximum(x, 1e-9))


def rms_db(a):
    return float(db(np.sqrt(np.mean(a * a))))


def phone(a):
    """What a phone line keeps: 300 to 3400 Hz at 8 kHz."""
    b = signal.sosfiltfilt(signal.butter(4, [300, 3400], btype="band", fs=R, output="sos"), a)
    g = gcd(8000, R)
    return signal.resample_poly(b, 8000 // g, R // g)


def short_levels(a, r, win=0.4, hop=0.1):
    w, h = int(win * r), int(hop * r)
    if len(a) < w:
        return np.array([rms_db(a)])
    return np.array([rms_db(a[i:i + w]) for i in range(0, len(a) - w + 1, h)])


def room(a, wet=0.6, decay=0.45, seed=1, dull=2600):
    """Pushes a sound across the store: a short diffuse room tail, dulled."""
    rng = np.random.default_rng(seed)
    n = int(decay * 3 * R)
    ir = rng.standard_normal(n) * np.exp(-np.arange(n) / (decay * R / 3))
    ir[: int(0.012 * R)] = 0
    ir = filt(ir, 250, dull, 2)
    ir /= np.sqrt(np.sum(ir * ir))
    tail = signal.fftconvolve(a, ir)
    dry = np.concatenate([a, np.zeros(len(tail) - len(a))])
    return dry * (1 - wet) + tail * wet


def soften(a, over_db, win=0.03, ratio=0.75):
    """Turns down anything that pokes more than over_db above the typical level."""
    k = int(win * R)
    env = np.sqrt(signal.fftconvolve(a * a, np.ones(k) / k, mode="same").clip(1e-12))
    thresh = np.median(env) * 10 ** (over_db / 20)
    gain = np.minimum(1.0, (thresh / env)) ** ratio
    gain = signal.fftconvolve(gain, np.hanning(k) / np.hanning(k).sum(), mode="same")
    return a * gain


def level_out(a, strength=0.6, win=0.5, smooth=1.5):
    """Lifts lulls and eases swells so the bed never sinks far below its usual level (circular)."""
    n = len(a)
    k = int(win * R)
    ext = np.concatenate([a[-k:], a, a[:k]])
    env = np.sqrt(signal.fftconvolve(ext * ext, np.ones(k) / k, mode="same").clip(1e-12))[k:k + n]
    g_db = (np.median(db(env)) - db(env)) * strength
    s = int(smooth * R)
    ext = np.concatenate([g_db[-s:], g_db, g_db[:s]])
    g_db = signal.fftconvolve(ext, np.hanning(s) / np.hanning(s).sum(), mode="same")[s:s + n]
    return a * 10 ** (np.clip(g_db, -6, 9) / 20)


# ---------- the bed ----------
N = int(LOOP_S * R)

# 1) A real supermarket (Switzerland): people moving about, things being picked up and put
#    down, trolleys, a checkout some way off. It is 56 s long, so it is laid end to end with
#    crossfades, starting part-way in. Its own scanner beeps (about 1.1 kHz, every couple of
#    seconds) are turned right down so the checkout is not a constant beeping; the beeps you
#    do hear are the two short "checkout" events below, taken from the same recording.
# The first 3.6 s are left out: someone speaks close to the microphone there, and on a test call
# Vapi's transcript picked it up as a word (that was v1).
store = filt(cut("617520", 3.6, 55.8), lo=220)
store = notch(store, 1110, STORE_BEEP_CUT_DB, q=9)
store = soften(store, 11, ratio=0.6)
store = xfade_join(xfade_join(store, store, 3.0), store, 3.0)
store = seamless(store[int(10 * R):], N, 3.0)

# 2) A second supermarket, full of people (Prague): the low murmur of shoppers. Not English,
#    and kept low so no words come through. It is 47 s long, so it is also laid twice.
mur = filt(cut("370969", 1.5, 48.5), 220, 3200)
mur = soften(mur, 9, ratio=0.6)
mur = xfade_join(mur, mur, 3.0)
mur = seamless(mur[int(7 * R):], N, 3.0)


def ph_med(a):
    return float(np.median(short_levels(phone(a), 8000)))


mur *= 10 ** ((ph_med(store) + MURMUR_OVER_STORE_DB - ph_med(mur)) / 20)
bed = level_out(store + mur, strength=LEVEL_OUT)
BED = ph_med(bed)
BED_FULL = float(np.median(short_levels(bed, R)))

# ---------- the events ----------
# (start second, name, clip, dB that its loudest 0.4 s sits above the bed in the phone band)
checkout_a = room(fade(filt(cut("617520", 10.2, 15.6), 400, 3200), 0.8, 1.0), wet=0.55, seed=2)
checkout_b = room(fade(filt(cut("617520", 33.4, 37.6), 400, 3200), 0.8, 1.0), wet=0.55, seed=3)
printer = room(fade(filt(cut("210094", 1.2, 3.1), 300, 3400), 0.05, 0.3), wet=0.6, seed=4)
chime = room(fade(filt(cut("238428", 0.0, 1.9), 300, 3000), 0.01, 0.3), wet=0.7, decay=0.7, seed=5)
# The announcement itself: dulled to a narrow band and drowned in room tail so that it is
# only the sound of someone on the PA, with no words.
pa_voice = room(fade(filt(cut("421858", 159.0, 163.6), 350, 1300, 6), 0.5, 1.0), wet=0.92, decay=0.9, seed=6, dull=1400)

EVENTS = [
    (3.6, "produce bags rustling", fade(cut("365520", 0.0, 2.6), 0.05, 0.5), 4.0),
    (10.4, "checkout across the store (a few scanner beeps)", checkout_a, 3.0),
    (18.2, "shopping cart rolls past", fade(filt(cut("434885", 2.0, 9.2), lo=200), 2.6, 3.2), 5.0),
    (27.9, "crate set down", fade(filt(cut("637634", 0.25, 1.35), lo=150), 0.01, 0.3), 3.5),
    (36.5, "PA chime", chime, 3.0),
    (38.6, "muffled PA announcement", pa_voice, 1.0),
    (47.3, "bag handled", fade(cut("531073", 8.6, 11.4), 0.1, 0.6), 3.5),
    (53.2, "checkout across the store (a few scanner beeps)", checkout_b, 2.5),
    (57.0, "receipt printer across the store", printer, 1.5),
    (62.4, "shopping cart rolls past, further off", fade(filt(cut("434885", 9.6, 15.4), 200, 3000), 2.2, 2.8), 3.5),
    (69.8, "crates stacked", fade(filt(cut("637634", 3.0, 5.1), lo=150), 0.02, 0.5), 3.5),
    (75.1, "produce bag rustle", fade(cut("365520", 4.95, 6.55), 0.05, 0.4), 3.0),
]

mix = bed.copy()
layers = []
for start, name, clip, over in EVENTS:
    # Level by the phone band, but never let it stand out more than 2 dB further at full bandwidth.
    g_phone = BED + over - float(short_levels(phone(clip), 8000).max())
    g_full = BED_FULL + over + 2.0 - float(short_levels(clip, R).max())
    clip = clip * 10 ** (min(g_phone, g_full) / 20)
    i = int(start * R)
    assert i + len(clip) < N - int(0.5 * R), name  # nothing distinctive across the loop point
    mix[i:i + len(clip)] += clip
    layers.append((start, name, clip))

# ---------- master ----------
mix *= 10 ** ((TARGET_RMS_DB - rms_db(mix)) / 20)
lim = 10 ** (-12 / 20)  # soft ceiling for stray clicks
knee = lim * 0.6
big = np.abs(mix) > knee
mix[big] = np.sign(mix[big]) * (knee + (lim - knee) * np.tanh((np.abs(mix[big]) - knee) / (lim - knee)))
mix *= 10 ** ((TARGET_RMS_DB - rms_db(mix)) / 20)

w = wave.open(OUT, "wb")
w.setnchannels(1)
w.setsampwidth(2)
w.setframerate(R)
w.writeframes((np.clip(mix, -1, 1) * 32767).round().astype("<i2").tobytes())
w.close()

# ---------- report ----------
g = 10 ** ((TARGET_RMS_DB - rms_db(bed)) / 20)
print(f"{OUT}: {len(mix) / R:.1f} s, rms {rms_db(mix):.1f} dBFS, peak {float(db(np.abs(mix).max())):.1f} dBFS")
pm = phone(mix)
s = short_levels(pm, 8000)
print(f"phone band: rms {rms_db(pm):.1f}, bed (median 0.4 s level) {np.median(s):.1f}, quietest {s.min():.1f}, loudest {s.max():.1f}")
for start, name, clip in layers:
    i = int(start * R)
    seg = phone(mix[i:i + len(clip)])
    print(f"  {start:5.1f}s {len(clip) / R:4.1f}s  {name:52s} loudest 0.4 s is {short_levels(seg, 8000).max() - np.median(s):+.1f} dB vs bed")
