#!/usr/bin/env python3
"""Edita el video de la chica: subtítulos palabra por palabra, emojis, bote en "a flote", llave de auto con sonido."""
import json, os, subprocess, wave
import numpy as np
AQUI = os.path.dirname(os.path.abspath(__file__))
SRC = '/root/.claude/uploads/6a94de8f-5f95-5faa-91d2-e2dcb9b27c60/a3667310-complet_0202_queda.mp4'
TMP = os.path.join(AQUI, '_tmp'); OUT = os.path.join(AQUI, 'salida'); os.makedirs(TMP, exist_ok=True); os.makedirs(OUT, exist_ok=True)
FPS = 30; SR = 44100
dur = float(subprocess.check_output(['ffprobe', '-v', 'error', '-show_entries', 'format=duration', '-of', 'csv=p=0', SRC]))

# ---------- palabras ----------
raw = [w for s in json.load(open(os.path.join(AQUI, 'trans.json'))) for w in s['words']]
toks = [{'t': w['w'].strip(), 's': w['s'], 'e': w['e']} for w in raw]
REP = {'mesas': 'meses', 'Poderlo': 'Tenerlo', 'entre': 'en', 'testiado': 'testeado'}
out = []; i = 0
while i < len(toks):
    w = dict(toks[i]); b = w['t'].strip('¿?.,')
    if b == 'cien' and i + 2 < len(toks) and toks[i + 1]['t'] == 'por':
        w['t'] = '100%' + (toks[i + 2]['t'][-1] if toks[i + 2]['t'][-1] in '.,' else ''); w['e'] = toks[i + 2]['e']; i += 3; out.append(w); continue
    if b == 'cero' and i + 1 < len(toks) and toks[i + 1]['t'].startswith('kil'):
        w['t'] = '0 km'; w['e'] = toks[i + 1]['e']; i += 2; out.append(w); continue
    if b in REP: w['t'] = w['t'].replace(b, REP[b])
    if 11 < w['s'] < 14.5:
        if b == 'un': w['t'] = '1'
        if b == 'tres': w['t'] = '3'
    out.append(w); i += 1
CLAVE = {'app', 'flote', '3', '100%', '100%.', 'récord', 'llave', '0 km', 'error.', 'clic', 'YA', 'urgente'}
g = 0; n = 0
for k, w in enumerate(out):
    if k and (n >= 4 or out[k - 1]['t'][-1] in '.,?' or w['s'] - out[k - 1]['e'] > 0.45):
        g += 1; n = 0
    w['g'] = g; n += 1; w['k'] = w['t'].strip('¿?,') in CLAVE or w['t'] in CLAVE
for k, w in enumerate(out):
    nxt = out[k + 1]['s'] if k + 1 < len(out) else dur
    w['e'] = min(max(w['e'], w['s'] + .15), nxt)

R, L = (850, 1060), (70, 1060)
EMO = [(3.2, '📱', R), (5.6, '⏳', L), (10.0, '💭', R), (11.8, '⚡', L), (13.9, '📅', R), (16.3, '💯', L), (17.8, '🏆', R),
       (19.1, '💻', L), (20.0, '🎨', R), (22.6, '✨', L), (25.3, '🙌', R), (32.2, '🚀', L), (33.7, '📊', R), (34.5, '📄', L),
       (37.4, '✅', R), (40.2, '🚫', L), (43.4, '👨‍💻', R)]
D = {'words': out, 'emojis': [{'s': s, 'e': e, 'x': p[0], 'y': p[1], 'd': 1.4} for s, e, p in EMO],
     'cortinas': [{'tipo': 'bote', 'a': 6.95, 'b': 9.9},
                  {'tipo': 'cien', 'a': 16.0, 'b': 17.6, 'txt': 'Terminada al', 'sello': '✅ Lista para usar'},
                  {'tipo': 'llave', 'a': 27.45, 'b': 31.0},
                  {'tipo': 'cien', 'a': 36.05, 'b': 37.9, 'txt': 'Testeada al', 'sello': '✅ Sin errores'}],
     'beep': [28.05, 28.3], 'km': 29.9, 'cta': 46.35, 'total': dur}
json.dump(D, open(os.path.join(AQUI, '_timeline.json'), 'w'), ensure_ascii=False)

# ---------- efectos de sonido ----------
n = int(dur * SR) + SR; fx = np.zeros(n)
def add(t, sig, v=1.0):
    a = int(t * SR); b = min(n, a + len(sig)); fx[a:b] += v * sig[:b - a]
def env(L, a=.004, d=.08):
    x = np.arange(L) / SR; return np.minimum(1, x / a) * np.exp(-x / d)
def pop():
    L = int(.09 * SR); x = np.arange(L) / SR; f = 500 + 900 * x / .09
    return np.sin(2 * np.pi * np.cumsum(f) / SR) * env(L, .002, .03)
rng = np.random.default_rng(3)
for s, _, _ in EMO: add(s, pop(), .22)
# whoosh + olas del bote
L = int(.7 * SR); x = np.arange(L) / SR; wn = rng.standard_normal(L)
wn = np.convolve(wn, np.ones(30) / 30, 'same'); add(6.75, wn * np.sin(np.pi * x / .7) ** 2, .5)
L = int(3.4 * SR); x = np.arange(L) / SR; wv = np.convolve(rng.standard_normal(L), np.ones(120) / 120, 'same')
add(6.9, wv * (0.6 + 0.4 * np.sin(2 * np.pi * .7 * x)) * np.minimum(1, x / .4) * np.minimum(1, (3.4 - x) / .5), 1.6)
for c in D['cortinas']:
    L = int(.5 * SR); x = np.arange(L) / SR; wn2 = np.convolve(rng.standard_normal(L), np.ones(25) / 25, 'same')
    add(c['a'] - .18, wn2 * np.sin(np.pi * x / .5) ** 2, .45)
    if c['tipo'] == 'cien':
        L = int(.9 * SR); x = np.arange(L) / SR
        add(c['a'] + .95, (np.sin(2 * np.pi * 1760 * x) + .6 * np.sin(2 * np.pi * 2637 * x)) * np.exp(-x / .25), .16)
        for k in range(8): add(c['a'] + .15 + k * .1, pop(), .07)
# llavero: tintineo metálico al caer
for k, dt in enumerate([0.0, .07, .16, .29, .45]):
    L = int(.25 * SR); x = np.arange(L) / SR
    sig = sum(np.sin(2 * np.pi * f * x) for f in (3100 + 400 * k, 4700 + 230 * k, 6200)) / 3 * env(L, .001, .05)
    add(27.45 + 0.45 + dt, sig, .18)
# alarma: chirp-chirp + clac de seguro
for t0 in D['beep']:
    L = int(.11 * SR); x = np.arange(L) / SR
    sig = (np.sign(np.sin(2 * np.pi * 2750 * x)) * .5 + np.sin(2 * np.pi * 2750 * x) * .5) * np.minimum(1, x / .004) * np.minimum(1, (.11 - x) / .01)
    add(t0, sig, .22)
L = int(.25 * SR); x = np.arange(L) / SR
clunk = (np.sin(2 * np.pi * (90 - 40 * x) * x) * np.exp(-x / .05) + np.convolve(rng.standard_normal(L), np.ones(8) / 8, 'same') * np.exp(-x / .02) * .8)
add(D['beep'][1] + .18, clunk, .7)
# clic final
L = int(.03 * SR); add(46.4, rng.standard_normal(L) * env(L, .0005, .006), .4); add(46.42, pop(), .3)
fx = np.clip(fx, -1, 1)
with wave.open(os.path.join(TMP, 'sfx.wav'), 'wb') as w:
    w.setnchannels(1); w.setsampwidth(2); w.setframerate(SR); w.writeframes((fx * 32767).astype(np.int16).tobytes())

# ---------- render y composición ----------
fr = os.path.join(TMP, 'frames'); os.makedirs(fr, exist_ok=True)
subprocess.run(['node', os.path.join(AQUI, '..', 'servicios', 'render.cjs'), os.path.join(AQUI, 'overlay.html'), str(dur), fr, str(FPS)], check=True)
final = os.path.join(OUT, 'video-app-en-3-dias-editado.mp4')
subprocess.run(['ffmpeg', '-loglevel', 'error', '-y', '-i', SRC, '-framerate', str(FPS), '-i', os.path.join(fr, '%05d.png'), '-i', os.path.join(TMP, 'sfx.wav'),
 '-filter_complex', '[0:v]scale=1080:1920:flags=lanczos,setsar=1,fps=30[b];[b][1:v]overlay=0:0[v];'
 '[0:a]aformat=sample_rates=48000:channel_layouts=stereo[o];[2:a]aresample=48000,pan=stereo|c0=c0|c1=c0[s];[o][s]amix=inputs=2:duration=first:normalize=0,alimiter=limit=0.94:level=false[a]',
 '-map', '[v]', '-map', '[a]', '-c:v', 'libx264', '-preset', 'medium', '-crf', '18', '-pix_fmt', 'yuv420p', '-ar', '48000', '-ac', '2', '-c:a', 'aac', '-b:a', '192k',
 '-movflags', '+faststart', final], check=True)
print('✅', final)
