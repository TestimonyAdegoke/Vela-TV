"""The music and effects in the games, made from plain waves: no recordings by anyone else. studio/voice.py packs what clips() and tunes() return."""
import numpy as np
R = 24000; rng = np.random.default_rng(7)
hz = lambda n: 440 * 2 ** ((n - 69) / 12); T = lambda s: np.arange(int(s * R)) / R
def ring(x, s=.9, wet=.22): # a small bright room
    n = int(s * R); h = rng.standard_normal(n) * np.exp(-np.arange(n) / R * 6.5 / s); h = np.convolve(h, np.ones(5) / 5, 'same'); h /= np.sqrt((h ** 2).sum()); m = len(x) + n; w = np.fft.irfft(np.fft.rfft(x, m) * np.fft.rfft(h, m), m); return np.pad(x, (0, n)) + wet * w
def marimba(n, s=.7, g=1): t = T(s); f = hz(n); return g * (np.sin(2 * np.pi * f * t) * np.exp(-t * 6) + .28 * np.sin(2 * np.pi * 3.93 * f * t) * np.exp(-t * 19) + .08 * np.sin(2 * np.pi * 9.2 * f * t) * np.exp(-t * 45)) * np.minimum(1, t / .003)
def bell(n, s=1.6, g=1): t = T(s); f = hz(n); return g * sum(a * np.sin(2 * np.pi * f * m * t) * np.exp(-t * d) for m, a, d in [(1, .7, 2.6), (2, .4, 3.6), (3.01, .22, 5.5), (5.4, .1, 9)]) * np.minimum(1, t / .003)
def pluck(n, s=.6, g=1): t = T(s); f = hz(n); return g * sum(np.sin(2 * np.pi * f * k * t) / k ** 1.4 * np.exp(-t * (4 + 2.6 * k)) for k in range(1, 7)) * np.minimum(1, t / .004)
def pad(n, s, g=1): t = T(s); f = hz(n); e = np.minimum(1, t / .5) * np.minimum(1, (s - t) / .6); return g * e * (np.sin(2 * np.pi * f * t) + .5 * np.sin(2 * np.pi * f * 1.003 * t) + .16 * np.sin(4 * np.pi * f * t))
def bass(n, s=.5, g=1): t = T(s); f = hz(n); return g * np.tanh(1.6 * np.sin(2 * np.pi * f * t) + .3 * np.sin(4 * np.pi * f * t)) * np.exp(-t * 3.4) * np.minimum(1, t / .006)
def kick(g=1): t = T(.3); return g * np.sin(2 * np.pi * (46 * t + 9 * (1 - np.exp(-t * 26)) / 2.6)) * np.exp(-t * 12)
def hat(g=1, s=.06): x = rng.standard_normal(int(s * R)); x = np.diff(x, prepend=0); return g * x * np.exp(-T(s) * 70)
def clap(g=1): x = np.diff(rng.standard_normal(int(.18 * R)), prepend=0); t = T(.18); return g * x * (np.exp(-t * 28) + .6 * np.exp(-((t - .012) ** 2) / 2e-5))
def sweep(a, b, s, noise=0): t = T(s); f = a * (b / a) ** (t / s); x = np.sin(2 * np.pi * np.cumsum(f) / R); e = np.sin(np.pi * np.minimum(1, t / s)) ** 1.2; return x * e + noise * np.convolve(rng.standard_normal(len(t)), np.ones(9) / 9, 'same') * e * 3
def lay(*parts): # (start, sound)
    n = max(int(a * R) + len(x) for a, x in parts); o = np.zeros(n)
    for a, x in parts: i = int(a * R); o[i:i + len(x)] += x
    return o
def level(x, peak=.6): return x * peak / np.abs(x).max()
PENTA = [60, 62, 64, 67, 69, 72, 74, 76, 79, 81]
def clips():
    c = {f'n{i}': ring(marimba(n)) for i, n in enumerate(PENTA)}
    c['tap'] = marimba(79, .16, .6); c['tick'] = marimba(88, .1, .5); c['yes'] = ring(lay((0, bell(72, 1)), (.08, bell(76, 1)), (.16, bell(79, 1.2)))); c['no'] = lay((0, marimba(55, .3)), (.13, marimba(51, .4)))
    c['good'] = ring(lay((0, bell(67, 1)), (.07, bell(72, 1)), (.14, bell(76, 1)), (.21, bell(84, 1.4)))); c['win'] = ring(lay(*[(i * .11, bell(n, 1.5)) for i, n in enumerate([60, 64, 67, 72, 76, 79])], (.7, bell(84, 2)), (.7, pad(60, 1.4, .3)), (.7, pad(67, 1.4, .3))))
    c['record'] = ring(lay(*[(t, pluck(n, .5) + pluck(n + 12, .5, .4)) for t, n in [(0, 67), (.13, 67), (.26, 67), (.4, 72), (.72, 71), (.88, 72), (1.04, 76)]], *[(1.04 + i * .06, bell(n, 1.4, .5)) for i, n in enumerate([84, 88, 91, 96, 100])], (1.04, pad(60, 1.5, .3)), (1.04, pad(64, 1.5, .3))), 1.1, .3)
    c['whoosh'] = sweep(300, 900, .3, .5) * .5; c['boing'] = lay((0, sweep(220, 520, .16)), (.13, sweep(480, 300, .16) * .5)); c['drop'] = lay((0, sweep(500, 180, .2) * .6), (.17, marimba(48, .4))); c['pop'] = sweep(420, 1100, .09); c['flip'] = lay((0, hat(.5, .05)), (.04, marimba(74, .14, .5)))
    c['coin'] = lay((0, bell(88, .5, .7)), (.07, bell(93, .8))); c['end'] = ring(lay((0, marimba(64, .5)), (.2, marimba(60, .5)), (.4, marimba(55, .8)))); c['up'] = ring(lay(*[(i * .06, marimba(n, .4)) for i, n in enumerate([60, 64, 67, 72, 76])])); c['down'] = ring(lay((0, sweep(900, 220, .55) * .6), (.5, marimba(48, .4)))); c['spark'] = ring(lay(*[(i * .045, bell(n, .7, .5)) for i, n in enumerate([84, 88, 91, 96, 98])]))
    return {k: level(v, .3 if k in ('tap', 'tick') else .5) for k, v in c.items()}
def tune(bpm, chords, mel, lead, beats=None, soft=1, bars=16):
    b = 60 / bpm; L = bars * 4 * b; p = []; r = np.random.default_rng(mel)
    motif = [[r.integers(0, 5) for _ in range(8)] for _ in range(3)]; gaps = [[r.random() < (.62 if i % 2 == 0 else .38) for i in range(8)] for _ in range(3)]; form = [0, 0, 1, 0, 0, 0, 1, 2] * 2
    for bar in range(bars):
        ch = chords[bar % len(chords)]; at = bar * 4 * b
        for n in ch: p.append((at, pad(n, 4 * b + .3, .085 * soft)))
        for k in ([0, 2] if soft > .7 else [0]): p.append((at + k * b, bass(ch[0] - 12, .9, .24)))
        for i in range(8): p.append((at + i * b / 2, pluck(ch[i % 3] + (12 if i % 4 == 3 else 0), .5, .085)))
        m = form[bar % 16]; sc = sorted({n % 12 for n in ch} | {(ch[0] + 2) % 12, (ch[0] + 9) % 12} if m < 2 else {n % 12 for n in ch}); notes = [72 + (s - 72 % 12) % 12 for s in sc]; notes = sorted(notes)
        for i in range(8):
            if gaps[m][i]: p.append((at + i * b / 2, lead(notes[motif[m][i] % len(notes)], .9, .2)))
        if beats:
            for i in range(4): p.append((at + i * b, kick(.5 if beats > 1 else .22)) if beats > 1 or i % 2 == 0 else (at + i * b, hat(.05)))
            for i in range(8): p.append((at + i * b / 2, hat(.09 if beats > 1 and i % 2 else .035)))
            if beats > 1: p += [(at + b, clap(.12)), (at + 3 * b, clap(.12))]
    x = ring(lay(*p), 1.1, .2); n = int(L * R); o = x[:n].copy(); tail = x[n:n * 2]; o[:len(tail)] += tail; return level(o, .75) # what rings on at the end sounds under the beginning, so it loops
C, F, G, Am, Dm, Em, Bb, Eb = [60, 64, 67], [53, 57, 60], [55, 59, 62], [57, 60, 64], [50, 53, 57], [52, 55, 59], [58, 62, 65], [51, 55, 58]
def tunes():
    return {'tune-day': tune(96, [C, Am, F, G], 3, marimba, 1), 'tune-calm': tune(72, [F, C, Dm, C], 11, bell, None, .8, 12), 'tune-night': tune(66, [Am, F, C, Em], 5, bell, None, .6, 12),
            'tune-dance': tune(116, [C, G, Am, F], 21, marimba, 2), 'tune-party': tune(126, [Am, F, C, G], 8, pluck, 2), 'tune-funk': tune(108, [Dm, Bb, F, C], 14, marimba, 2)}
