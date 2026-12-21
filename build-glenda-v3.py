#!/usr/bin/env python3
"""Rebuilds Glenda's fireplace-and-parlor loop from its original recordings.

Usage:  python3 build-glenda-v3.py <folder with the three source WAVs> <output folder>

Sources (Internet Archive, Public Domain Mark 1.0), each converted first with
  afconvert -f WAVE -d LEI16@16000 -c 1 in.mp3 out.wav
  glenda_fire1.wav  https://archive.org/download/Red_Library_Fire/R09-67-Small%20Crackling%20Fire.mp3
  glenda_fire2.wav  https://archive.org/download/Red_Library_Fire/R09-54-Clear%20Crackling%20Flames.mp3
  glenda_waltz.wav  https://archive.org/download/loc-jukebox-125528-southern-roses-waltz/jukebox-125528_southern-roses-waltz.mp3

The helper functions and layer processing are the November 2026 build, unchanged; with
FIRE_GAIN_DB = 0 this reproduces glenda-cozy-fireplace-v2.wav (to within one 16-bit step).
v3 changes one number: the fire layer is mixed 9 dB lower. The music layer's gain is frozen
at the value it had in v2, so the music is at exactly the same level as before.
"""
import sys
FIRE_GAIN_DB = -9.0        # fire layer relative to v2 (0 = the v2 balance)
CONFERENCE_LIFT_DB = 4.0   # whole-mix lift for the 3-way (Twilio conference) variant
SRC, OUT = sys.argv[1].rstrip("/") + "/", sys.argv[2].rstrip("/") + "/"

import wave, struct, math

SR = 16000

def read_wav(path):
    with wave.open(path, "r") as w:
        assert w.getframerate() == SR and w.getnchannels() == 1 and w.getsampwidth() == 2
        n = w.getnframes()
        raw = w.readframes(n)
    return [s / 32768.0 for s in struct.unpack(f"<{n}h", raw)]

def write_wav(path, samples):
    with wave.open(path, "w") as w:
        w.setnchannels(1)
        w.setsampwidth(2)
        w.setframerate(SR)
        pcm = struct.pack(f"<{len(samples)}h", *[max(-32767, min(32767, int(round(v * 32767)))) for v in samples])
        w.writeframes(pcm)

def trim_silence(samples, thresh=0.008, pad_sec=0.15):
    n = len(samples)
    start = 0
    for i in range(0, n, 160):
        if max(abs(x) for x in samples[i:i+160]) > thresh:
            start = max(0, i - int(pad_sec * SR))
            break
    end = n
    for i in range(n - 160, 0, -160):
        if max(abs(x) for x in samples[i:i+160]) > thresh:
            end = min(n, i + 160 + int(pad_sec * SR))
            break
    return samples[start:end]

def bandpass(samples, hp_hz=200.0, lp_hz=3000.0):
    dt = 1.0 / SR
    rc_hp = 1.0 / (2.0 * math.pi * hp_hz)
    a_hp = rc_hp / (rc_hp + dt)
    rc_lp = 1.0 / (2.0 * math.pi * lp_hz)
    a_lp = dt / (rc_lp + dt)
    hp_y = hp_x = lp1 = lp2 = 0.0
    out = [0.0] * len(samples)
    for i, x in enumerate(samples):
        hp_y = a_hp * (hp_y + x - hp_x)
        hp_x = x
        lp1 += a_lp * (hp_y - lp1)
        lp2 += a_lp * (lp1 - lp2)
        out[i] = lp2
    return out

def smooth_leveler(samples, target_rms=0.10, max_peak=0.25, comp=0.32):
    win = int(SR * 0.4)
    hop = int(SR * 0.05)
    n = len(samples)
    gains = []
    for s in range(0, n, hop):
        chunk = samples[s:min(n, s + win)]
        rms = math.sqrt(sum(v*v for v in chunk) / max(len(chunk), 1))
        if rms < 1e-4:
            gains.append(1.0)
        else:
            desired = target_rms * ((rms / target_rms) ** comp)
            gains.append(min(5.0, max(0.2, desired / rms)))
    radius = 18
    sg = [sum(gains[max(0, i-radius):min(len(gains), i+radius+1)]) / (min(len(gains), i+radius+1) - max(0, i-radius)) for i in range(len(gains))]
    out = [0.0] * n
    for i, x in enumerate(samples):
        y = x * sg[min(len(sg) - 1, i // hop)]
        out[i] = max_peak * math.tanh(y / max_peak)
    return out

def crossfade_concat(seg_a, seg_b, xf_sec=2.5):
    xf = min(int(xf_sec * SR), len(seg_a) // 3, len(seg_b) // 3)
    res = list(seg_a[:-xf])
    for i in range(xf):
        t = i / xf
        res.append(seg_a[len(seg_a) - xf + i] * math.cos(t * math.pi * 0.5) + seg_b[i] * math.sin(t * math.pi * 0.5))
    res.extend(seg_b[xf:])
    return res

def make_seamless_loop(samples, xf_sec=2.5):
    xf = min(int(xf_sec * SR), len(samples) // 4)
    tail = samples[-xf:]
    body = list(samples[:-xf])
    for i in range(xf):
        t = i / xf
        body[i] = body[i] * math.sin(t * math.pi * 0.5) + tail[i] * math.cos(t * math.pi * 0.5)
    return body

def tile_to_length(seg, target_samples, xf_sec=2.0):
    out = list(seg)
    while len(out) < target_samples + int(xf_sec * SR):
        out = crossfade_concat(out, seg, xf_sec)
    return make_seamless_loop(out[:target_samples + int(xf_sec * SR)], xf_sec)

def normalize_rms(samples, target_db=-19.5, peak_cap=0.45):
    rms = math.sqrt(sum(v*v for v in samples) / max(len(samples), 1))
    scale = (10 ** (target_db / 20.0)) / max(rms, 1e-9)
    out = [peak_cap * math.tanh((v * scale) / peak_cap) for v in samples]
    f_rms = math.sqrt(sum(v*v for v in out) / max(len(out), 1))
    f_pk = max(abs(v) for v in out)
    return out, 20 * math.log10(max(f_rms, 1e-9)), 20 * math.log10(max(f_pk, 1e-9))

def add_burst(bed, clip, start_sec, dur_sec, gain, clip_offset_sec=0.0):
    s0 = int(start_sec * SR)
    c0 = int(clip_offset_sec * SR)
    n = min(int(dur_sec * SR), len(clip) - c0, len(bed) - s0)
    if n <= 0:
        return
    fade = min(int(0.35 * SR), n // 4)
    for i in range(n):
        env = 1.0
        if i < fade:
            env = i / fade
        elif i > n - fade:
            env = (n - i) / fade
        bed[s0 + i] += clip[c0 + i] * gain * env

g_fire = trim_silence(read_wav(SRC + "glenda_fire1.wav"), thresh=0.005)
g_fire = bandpass(g_fire, 140, 3600)
g_fire = smooth_leveler(g_fire, target_rms=0.095, max_peak=0.26, comp=0.4)
g_fire_loop = tile_to_length(g_fire, int(92 * SR), xf_sec=2.0)

g_pop = bandpass(trim_silence(read_wav(SRC + "glenda_fire2.wav"), thresh=0.005), 250, 3800)
g_pop = smooth_leveler(g_pop, 0.08, 0.22)
for t0 in [3.0, 14.0, 26.0, 39.0, 51.0, 64.0, 77.0, 86.0]:
    add_burst(g_fire_loop, g_pop, t0, 3.5, 0.45, 0.0)

g_waltz = trim_silence(read_wav(SRC + "glenda_waltz.wav"), thresh=0.008)
g_waltz = bandpass(g_waltz, 320, 2200)
g_waltz = smooth_leveler(g_waltz, target_rms=0.055, max_peak=0.14, comp=0.30)
g_waltz_loop = tile_to_length(g_waltz, len(g_fire_loop), xf_sec=2.5)
n = min(len(g_fire_loop), len(g_waltz_loop))

def rms(x):
    return math.sqrt(sum(v * v for v in x) / len(x))

# Master gains exactly as v1/v2 derived them, from the original full-fire mix, then frozen.
PEAK_CAP = 0.36
mix0 = [g_fire_loop[i] * 0.95 + g_waltz_loop[i] * 0.65 for i in range(n)]
scale1 = (10 ** (-19.5 / 20)) / rms(mix0)                      # v1: level to -19.5 dBFS
v1 = [PEAK_CAP * math.tanh(v * scale1 / PEAK_CAP) for v in mix0]
scale2 = (10 ** (-32.5 / 20)) / rms(v1)                        # v2: v1 turned down to -32.5 dBFS

fire_gain = 10 ** (FIRE_GAIN_DB / 20)
mix = [g_fire_loop[i] * 0.95 * fire_gain + g_waltz_loop[i] * 0.65 for i in range(n)]
v3 = [PEAK_CAP * math.tanh(v * scale1 / PEAK_CAP) * scale2 for v in mix]
lift = 10 ** (CONFERENCE_LIFT_DB / 20)
for name, x in (("glenda-cozy-fireplace-v3.wav", v3), ("glenda-cozy-fireplace-v3-conference.wav", [v * lift for v in v3])):
    write_wav(OUT + name, x)
    print(f"{name}: {len(x)/SR:.1f} s, RMS {20*math.log10(rms(x)):.1f} dBFS, peak {20*math.log10(max(abs(v) for v in x)):.1f} dBFS")
