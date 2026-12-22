"""Original soundtrack for the HCRM demo: lounge-house in D major, 100 BPM, 72 s, every hit on the beat grid."""
import numpy as np
from scipy.signal import butter, sosfilt, fftconvolve, sawtooth
from scipy.io import wavfile

SR = 48000
DUR = 72.0
BEAT = 0.6; STEP = BEAT / 4; BAR = BEAT * 4
N = int(SR * (DUR + 0.5))
rng = np.random.default_rng(7)

bus = {k: np.zeros((N, 2)) for k in ['keys', 'pad', 'bass', 'lead', 'drums', 'sfx', 'bell']}
send = np.zeros((N, 2))
kick_times = []

def f_(m): return 440.0 * 2 ** ((m - 69) / 12)
def bp(lo, hi, order=2): return butter(order, [lo, hi], btype='band', fs=SR, output='sos')
def hp(fc, order=2): return butter(order, fc, btype='high', fs=SR, output='sos')
def lp(fc, order=2): return butter(order, fc, btype='low', fs=SR, output='sos')

def put(name, t0, sig, gain=1.0, pan=0.0, rev=0.0):
    i = int(round(t0 * SR));
    if i >= N: return
    sig = sig[: N - i]
    l = np.cos((pan + 1) * np.pi / 4); r = np.sin((pan + 1) * np.pi / 4)
    st = np.stack([sig * l, sig * r], 1) * gain * np.sqrt(2)
    bus[name][i:i + len(sig)] += st
    if rev: send[i:i + len(sig)] += st * rev

def tt(d): return np.arange(int(d * SR)) / SR

# ------------------------------------------------------------------ instruments
def rhodes(m, dur, vel=0.8):
    f = f_(m); t = tt(dur + 1.6)
    idx = (1.6 * vel) * np.exp(-t / 0.22) + 0.25
    car = np.sin(2 * np.pi * f * t + idx * np.sin(2 * np.pi * f * t))
    tine = 0.12 * vel * np.sin(2 * np.pi * f * 7.02 * t) * np.exp(-t / 0.035)
    sub = 0.25 * np.sin(2 * np.pi * f * 2 * t) * np.exp(-t / 0.6)
    env = (1 - np.exp(-t / 0.003)) * np.exp(-t / (1.4 + 120 / f))
    rel = np.where(t > dur, np.exp(-(t - dur) / 0.18), 1.0)
    trem = 1 + 0.12 * np.sin(2 * np.pi * 4.2 * t)
    return (car + tine + sub) * env * rel * trem * vel

def pad(m, dur):
    f = f_(m); t = tt(dur + 1.2)
    s = sum(sawtooth(2 * np.pi * f * (1 + d) * t + ph) for d, ph in [(-0.004, 0), (0, 1.1), (0.0045, 2.3)]) / 3
    s = sosfilt(lp(1100, 2), s)
    env = (1 - np.exp(-t / 0.35)) * np.where(t > dur, np.exp(-(t - dur) / 0.45), 1.0)
    return s * env

def bass(m, dur, vel=1.0):
    f = f_(m); t = tt(dur + 0.25)
    s = np.sin(2 * np.pi * f * t) + 0.35 * np.sin(2 * np.pi * 2 * f * t) * np.exp(-t / 0.25) + 0.1 * np.sin(2 * np.pi * 3 * f * t) * np.exp(-t / 0.1)
    env = (1 - np.exp(-t / 0.006)) * np.exp(-t / 0.9) * np.where(t > dur, np.exp(-(t - dur) / 0.06), 1.0)
    return np.tanh(1.6 * s * env) * vel

def kick(vel=1.0):
    t = tt(0.6); fr = 46 + 95 * np.exp(-t / 0.035)
    ph = 2 * np.pi * np.cumsum(fr) / SR
    s = np.sin(ph) * np.exp(-t / 0.30) + 0.25 * sosfilt(hp(2500), rng.standard_normal(len(t))) * np.exp(-t / 0.004)
    return np.tanh(1.4 * s) * vel

def snare(vel=1.0):
    t = tt(0.5)
    n = sosfilt(bp(1200, 7000), rng.standard_normal(len(t))) * np.exp(-t / 0.11)
    tone = np.sin(2 * np.pi * 185 * t) * np.exp(-t / 0.06)
    return (0.75 * n + 0.45 * tone) * vel

def rim(vel=1.0):
    t = tt(0.12)
    return (np.sin(2 * np.pi * 1650 * t) * np.exp(-t / 0.012) + 0.5 * sosfilt(bp(2500, 8000), rng.standard_normal(len(t))) * np.exp(-t / 0.008)) * vel

def hat(open_=False, vel=1.0):
    d = 0.35 if open_ else 0.08; t = tt(d)
    return sosfilt(lp(11000, 2), sosfilt(hp(7000, 4), rng.standard_normal(len(t)))) * np.exp(-t / (0.16 if open_ else 0.022)) * vel

def shaker(vel=1.0):
    t = tt(0.1)
    return sosfilt(bp(4000, 9500), rng.standard_normal(len(t))) * (1 - np.exp(-t / 0.012)) * np.exp(-t / 0.035) * vel

def glock(m, vel=1.0, dec=1.0):
    f = f_(m); t = tt(dec * 2.2)
    s = np.sin(2 * np.pi * f * t) + 0.3 * np.sin(2 * np.pi * f * 2.76 * t) * np.exp(-t / 0.25) + 0.08 * np.sin(2 * np.pi * f * 5.4 * t) * np.exp(-t / 0.08)
    return s * (1 - np.exp(-t / 0.002)) * np.exp(-t / (0.7 * dec)) * vel

def marimba(m, vel=1.0):
    f = f_(m); t = tt(1.0)
    s = np.sin(2 * np.pi * f * t) + 0.35 * np.sin(2 * np.pi * f * 3.93 * t) * np.exp(-t / 0.04) + 0.12 * np.sin(2 * np.pi * f * 9.2 * t) * np.exp(-t / 0.015)
    return s * (1 - np.exp(-t / 0.0015)) * np.exp(-t / 0.32) * vel

def desk_bell(vel=1.0):
    f0 = f_(86); t = tt(3.5)  # D6
    parts = [(1.0, 1.0, 2.2), (2.32, .55, 1.1), (4.25, .35, .55), (6.63, .2, .3), (9.38, .12, .16)]
    s = sum(a * np.sin(2 * np.pi * f0 * r * t + r) * np.exp(-t / d) for r, a, d in parts)
    strike = sosfilt(bp(3000, 12000), rng.standard_normal(len(t))) * np.exp(-t / 0.004) * 0.6
    return (s * (1 - np.exp(-t / 0.001)) + strike) * vel * (1 + 0.03 * np.sin(2 * np.pi * 5.5 * t))

def whoosh(d=0.6, up=True, vel=1.0):
    n = int(d * SR); noise = rng.standard_normal(n); out = np.zeros(n); blk = 512
    for i in range(0, n, blk):
        p = i / n; p = p if up else 1 - p
        fc = 300 * (25 ** p)
        out[i:i + blk] = sosfilt(bp(max(80, fc * .6), min(16000, fc * 1.8)), noise[max(0, i - 2048):i + blk])[-len(noise[i:i + blk]):]
    t = np.arange(n) / n
    return out * np.sin(np.pi * t) ** 1.6 * vel

def riser(d, vel=1.0):
    n = int(d * SR); t = np.arange(n) / SR; p = t / d
    noise = rng.standard_normal(n); out = np.zeros(n); blk = 1024
    for i in range(0, n, blk):
        fc = 400 * (18 ** (i / n))
        out[i:i + blk] = sosfilt(bp(fc * .5, min(15000, fc * 2)), noise[max(0, i - 4096):i + blk])[-len(noise[i:i + blk]):]
    sweep = np.sin(2 * np.pi * np.cumsum(220 * 4 ** p) / SR) * 0.15
    return (out * 0.8 + sweep) * p ** 2.2 * vel

def click(vel=1.0):
    t = tt(0.05)
    return (np.sin(2 * np.pi * 2300 * t) * np.exp(-t / 0.004) + 0.4 * sosfilt(hp(4000), rng.standard_normal(len(t))) * np.exp(-t / 0.003)) * vel

def key(vel=1.0):
    t = tt(0.06)
    return (sosfilt(bp(2500, 9000), rng.standard_normal(len(t))) * np.exp(-t / 0.006) + 0.4 * np.sin(2 * np.pi * 1100 * t) * np.exp(-t / 0.01)) * vel

def scratch(d=0.22, vel=1.0):
    t = tt(d); n = sosfilt(bp(2200, 6500), rng.standard_normal(len(t)))
    am = 0.6 + 0.4 * np.sin(2 * np.pi * 34 * t + 3 * np.sin(2 * np.pi * 7 * t))
    return n * am * np.sin(np.pi * t / d) * vel

def thump(vel=1.0):
    t = tt(0.4); fr = 60 + 60 * np.exp(-t / 0.03)
    return np.sin(2 * np.pi * np.cumsum(fr) / SR) * np.exp(-t / 0.12) * vel

# ------------------------------------------------------------------ harmony
V = {'D': ([54, 57, 61, 64], 38), 'Bm': ([57, 61, 62, 66], 35), 'G': ([54, 57, 59, 62], 43), 'A': ([55, 59, 62, 66], 45),
     'F#m': ([57, 61, 64, 66], 42), 'Em': ([55, 59, 62, 66], 40)}
PROG = ['D', 'Bm', 'G', 'A'] * 4 + ['G', 'F#m', 'Em'] + ['D', 'Bm', 'G', 'A', 'D', 'Bm', 'G', 'A'] + ['D', 'G', 'D']
assert len(PROG) == 30
MEL = {'D': [(0, 78), (6, 76), (10, 69)], 'Bm': [(0, 74), (6, 73), (10, 66)], 'G': [(0, 71), (6, 69), (10, 74)], 'A': [(0, 76), (6, 74), (10, 71)]}
FULL = set(range(4, 16)) | set(range(19, 26)) | {27, 28}
HALF = {2, 3}
SUST = {0, 1, 16, 17, 18, 26, 29}

for b, ch in enumerate(PROG):
    t0 = b * BAR; notes, root = V[ch]
    # pad (louder in sparse sections)
    pg = 0.11 if b in SUST else 0.06
    for m in notes: put('pad', t0, pad(m, BAR + (1.5 if b == 29 else 0.05)), pg / 2, pan=(m % 5 - 2) * .15, rev=.35)
    # keys
    if b in SUST:
        for k, m in enumerate(notes): put('keys', t0 + k * 0.012, rhodes(m, BAR * (1.6 if b == 29 else .95), .55), .16, pan=(k - 1.5) * .2, rev=.3)
    else:
        for st, dur, v in [(0, .9, .8), (6, .25, .55), (10, .5, .65)]:
            for k, m in enumerate(notes): put('keys', t0 + st * STEP + k * 0.006, rhodes(m, dur, v), .15, pan=(k - 1.5) * .2, rev=.25)
    # bass
    if b in SUST:
        if b != 0: put('bass', t0, bass(root, BAR * .95, .7), .34)
    elif b >= 2:
        for st, dur, oct_ in [(0, .55, 0), (6, .22, 0), (8, .5, 0), (14, .12, 12)]:
            put('bass', t0 + st * STEP, bass(root + oct_, dur), .36)
    # lead
    if 7 <= b <= 14 or 19 <= b <= 25:
        for st, m in MEL.get(ch, []): put('lead', t0 + st * STEP, rhodes(m, .35, .6), .09, pan=.25, rev=.4)
    # drums
    if b in FULL or b in HALF:
        half = b in HALF
        kicks = [0, 8] if half else [0, 7, 8]
        for st in kicks: put('drums', t0 + st * STEP, kick(), .55); kick_times.append(t0 + st * STEP)
        for st in ([8] if half else [4, 12]): put('drums', t0 + st * STEP, snare(.8), .22, rev=.25)
        for st in range(0, 16, 2): put('drums', t0 + st * STEP, hat(vel=.55 if st % 4 else .8), .10, pan=.3)
        if not half:
            for st in range(1, 16, 2): put('drums', t0 + st * STEP, shaker(.6), .05, pan=-.35)
            if b % 2 == 1: put('drums', t0 + 14 * STEP, hat(True, .6), .07, pan=.3)
    elif b in (16, 17, 18, 26):
        for st in range(0, 16, 2): put('drums', t0 + st * STEP, shaker(.7), .055, pan=-.3)
        put('drums', t0 + 4 * STEP, rim(.7), .07, rev=.3); put('drums', t0 + 12 * STEP, rim(.7), .07, rev=.3)
# snare roll into the drop (bar 19 at 45.6 s)
for k in range(8): put('drums', 44.4 + k * STEP, snare(.3 + k * .07), .12, rev=.2)
put('sfx', 43.2, riser(2.4, 1.0), .16, rev=.2)
put('drums', 45.6, kick(1.1), .6); kick_times.append(45.6)

# ------------------------------------------------------------------ sound effects on the grid
put('bell', 0.02, desk_bell(1.0), .32, pan=-.1, rev=.35)
for k, m in enumerate([74, 76, 78, 81, 83, 86, 88, 90, 93]):  # tag flips
    put('sfx', 1.8 + k * .15, marimba(m, .8), .12, pan=-.5 + k * .12, rev=.25)
put('sfx', 3.3, marimba(50, 1.0), .2, rev=.3)
put('sfx', 3.6, riser(1.2, 1.0), .12, rev=.1)
put('drums', 4.8, kick(1.0), .45); put('sfx', 4.8, thump(1.0), .25)
for k, m in enumerate([86, 88, 90, 93, 98]): put('sfx', 5.1 + k * .15, glock(m, .8), .08, pan=-.4 + k * .2, rev=.4)
put('sfx', 7.4, whoosh(.9, True), .09, pan=.0, rev=.15)
put('sfx', 9.6, whoosh(.6, False), .07, rev=.15)
for k, m in enumerate([81, 83, 86]): put('sfx', 12.0 + k * .3, glock(m, .5), .06, pan=-.3 + k * .3, rev=.35)
put('sfx', 14.1, whoosh(.5, True), .06, rev=.1)
CLICKS = [18.6, 29.4, 30.3, 31.5, 33.0, 39.0, 40.0, 41.4, 46.2, 55.8]
for c in CLICKS: put('sfx', c, click(.9), .09, pan=-.1)
for k_ in [30.6, 31.8, 39.3, 40.05, 40.2]: put('sfx', k_, key(.9), .09, pan=.1)
put('sfx', 19.2, glock(86, .9, 1.4), .09, rev=.4); put('sfx', 19.5, glock(81, .8, 1.4), .08, rev=.4)
for i, m in enumerate([74, 78, 81, 76, 83]): put('sfx', 22.05 + i * .3, marimba(m, .7), .1, pan=-.2 + i * .1, rev=.3)
for i, m in enumerate([74, 78, 81, 86]): put('sfx', 33.15 + i * .15, glock(m, .7), .07, pan=-.3 + i * .2, rev=.4)
for i, m in enumerate([81, 78, 76, 74, 69]): put('sfx', 34.65 + i * .2, marimba(m, .7), .09, rev=.3)
put('sfx', 41.55, marimba(52, 1.0), .18, rev=.2); put('sfx', 41.7, marimba(50, 1.0), .16, rev=.2); put('sfx', 41.55, thump(.7), .12)
put('sfx', 46.6, whoosh(.8, True), .07, pan=.4)
put('sfx', 47.4, thump(1.0), .2); put('sfx', 47.4, glock(81, .7), .07, rev=.4)
put('sfx', 47.6, whoosh(.8, False), .05)
for i in range(8): put('sfx', 51.05 + i * .15, marimba([74, 76, 78, 81, 83, 86, 88, 90][i], .5), .06, pan=-.35 + i * .1, rev=.25)
for i, m in enumerate([81, 85, 88, 93]): put('sfx', 56.85 + i * .3, glock(m, .6), .07, pan=-.45 + i * .3, rev=.4)
for i in range(5): put('sfx', 60.6 + i * .3, scratch(.22, 1.0), .05, pan=-.2 + i * .1)
for w in [33.6, 38.4, 50.4, 55.2, 56.4, 60.0, 62.4]: put('sfx', w - .1, whoosh(.6, True), .07, pan=.5 if w in (33.6, 50.4, 56.4, 62.4) else -.5, rev=.1)
put('bell', 64.8, desk_bell(1.0), .3, pan=.1, rev=.4)
for k, m in enumerate([86, 88, 90, 93, 98]): put('sfx', 64.95 + k * .15, glock(m, .7), .07, pan=-.4 + k * .2, rev=.45)

# ------------------------------------------------------------------ mix
# sidechain duck on harmonic buses
duck = np.ones(N)
for kt in kick_times:
    i = int(kt * SR); n = min(int(.35 * SR), N - i)
    t = np.arange(n) / SR; duck[i:i + n] = np.minimum(duck[i:i + n], 1 - .32 * np.exp(-t / .1))
for k in ['keys', 'pad', 'bass', 'lead']: bus[k] *= duck[:, None]
# breakdown filter (bars 17-19): darken keys and pad
lp_sos = lp(1400, 2)
a, bnd = int(38.4 * SR), int(45.6 * SR)
for k in ['keys', 'pad']:
    seg = bus[k][a:bnd].copy(); fl = sosfilt(lp_sos, seg, axis=0)
    w = np.ones(bnd - a); r = int(.3 * SR); w[:r] = np.linspace(0, 1, r); w[-r:] = np.linspace(1, 0, r)
    bus[k][a:bnd] = seg * (1 - w[:, None]) + fl * w[:, None]
# reverb
t = np.arange(int(2.2 * SR)) / SR
ir = np.stack([rng.standard_normal(len(t)), rng.standard_normal(len(t))], 1) * np.exp(-t / .45)[:, None]
ir = sosfilt(lp(6500), ir, axis=0); ir[:int(.018 * SR)] = 0; ir /= np.sqrt((ir ** 2).sum(0))
wet = np.stack([fftconvolve(send[:, 0], ir[:, 0])[:N], fftconvolve(send[:, 1], ir[:, 1])[:N]], 1) * .55
G = {'keys': 1.0, 'pad': 1.0, 'bass': 1.0, 'lead': 1.0, 'drums': 1.0, 'sfx': 1.0, 'bell': 1.0}
mix = sum(bus[k] * G[k] for k in bus) + wet
mix = sosfilt(hp(28), mix, axis=0); mix = sosfilt(lp(16500, 2), mix, axis=0)
# fade in/out
n = N; tm = np.arange(n) / SR
mix *= np.clip((tm - 0) / .01, 0, 1)[:, None]
mix *= np.clip(1 - (tm - 71.2) / .8, 0, 1)[:, None]
mix = mix[: int(DUR * SR)]
# loudness: target ~ -16 dBFS RMS, soft limit
rms = np.sqrt((mix ** 2).mean()); mix *= 10 ** (-14.8 / 20) / rms
mix = np.tanh(mix * 1.15) / 1.15
peak = np.abs(mix).max(); mix *= min(1, 10 ** (-1 / 20) / peak)
print('rms dBFS', 20 * np.log10(np.sqrt((mix ** 2).mean())), 'peak', 20 * np.log10(np.abs(mix).max()))
wavfile.write('/home/claude/hcrm_demo/brag-output/work/soundtrack.wav', SR, (mix * 32767).astype(np.int16))
