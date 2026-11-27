#!/usr/bin/env python3
"""Video 9:16 de servicios KALLPA: voz argentina (Piper es_AR), texto cinético palabra por palabra
y clips de proyectos reales de Bruce. Capas: fondo -> clips -> overlay HTML transparente (Playwright)."""
import json, os, subprocess, sys, wave
import numpy as np

AQUI = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(AQUI, '..', '..', 'skills', 'marketing-de-redes-sociales', 'scripts'))
import video as fab  # decir(), musica(), asegurar_voz()

U = '/root/.claude/uploads/6a94de8f-5f95-5faa-91d2-e2dcb9b27c60/'
MARCA_ID = os.environ.get('MARCA', 'kallpa')   # kallpa | iamaster
MODO = os.environ.get('MODO', 'redes')         # redes (TikTok/IG: sin teléfono) | estados (WhatsApp: con +51)
MARCAS = {
 'kallpa': dict(nombre='KALLPA', mk='K', palabra='KALLPA', c1='#22d3ee', c2='#8b5cf6', c3='#f0abfc', bg='#070b18', archivo='KALLPA'),
 'iamaster': dict(nombre='IA MASTER', mk='IA', palabra='MASTER', c1='#FF3D7F', c2='#FF8A00', c3='#FFC93C', bg='#1E1433', archivo='IAMASTER'),
}
M = MARCAS[MARCA_ID]
for _k in ('c1', 'c2', 'c3'):
    _h = M[_k].lstrip('#'); M[_k + 'rgb'] = ','.join(str(int(_h[i:i + 2], 16)) for i in (0, 2, 4))
OUT = os.path.join(AQUI, 'salida'); os.makedirs(OUT, exist_ok=True)
TMP = os.path.join(AQUI, '_tmp', f'{MARCA_ID}-{MODO}'); os.makedirs(TMP, exist_ok=True)
VOZ_DIR = os.path.join(AQUI, '_tmp', 'voz'); os.makedirs(VOZ_DIR, exist_ok=True)
FPS = 30
CLIP = dict(x=40, y=500, w=1000, h=880)  # ventana del clip (recorte 1280x636)

# clip: lista de (archivo, inicio, duración_fuente, recorte_superior)
ESCENAS = [
 dict(id='gancho', voz='¿Todavía manejás tu negocio con cuadernos, Excel y WhatsApp?',
      sub='¿Todavía manejás tu negocio con cuadernos, Excel y WhatsApp?',
      titulo='¿Todavía con *cuadernos* y *Excel*?', tipo='caos'),
 dict(id='mira', voz='Mirá todo lo que creamos con inteligencia artificial.',
      sub='Mirá todo lo que creamos con inteligencia artificial 👇', titulo='Mirá lo que *creamos* 👇',
      clip=[('2682c5b2-005', 14.2, 3.2, 54, 330)], chip='✅ Proyectos reales · hechos por nosotros'),
 dict(id='webs', voz='Páginas web que venden por vos, las veinticuatro horas.',
      sub='Páginas web que venden por vos, las 24 horas.', titulo='Páginas *web* que venden',
      clip=[('2682c5b2-005', 0.2, 4.6, 54)], chip='🌐 Mini webs para negocios'),
 dict(id='catalogos', voz='Catálogos digitales y plataformas completas.',
      sub='Catálogos digitales y plataformas completas.', titulo='*Catálogos* y plataformas',
      clip=[('2682c5b2-005', 19.0, 2.4, 54, 700), ('2682c5b2-005', 24.0, 2.4, 54, 700)], chip='🛍️ Catálogos · Mensajes digitales'),
 dict(id='editor', voz='Mi propio editor de video.',
      sub='Mi propio editor de video 🎬', titulo='Mi propio *editor de video*',
      clip=[('0cbf9cae-001', 0.0, 1.9, 0, 640)], chip='🎬 CutMaster Studio'),
 dict(id='diseno', voz='Un programa de diseño profesional.',
      sub='Un programa de diseño profesional 🎨', titulo='Programa de *diseño*',
      clip=[('4aca9692-002', 16.6, 4.2, 0, 560)], chip='🖌️ PixelMaster Studio'),
 dict(id='trazo', voz='Ilustración vectorial, hecha desde cero.',
      sub='Ilustración vectorial, hecha desde cero ✏️', titulo='Ilustración *vectorial*',
      clip=[('ee35ed84-003', 28.5, 2.6, 0, 560), ('ee35ed84-003', 46.5, 2.4, 0, 560)], chip='✏️ Trazo Studio'),
 dict(id='tresd', voz='Y hasta aplicaciones en tres D para colegios.',
      sub='Y hasta aplicaciones en 3D para colegios 🧊', titulo='Apps en *3D*',
      clip=[('688a1cc0-0007', 14.0, 2.6, 54, 560), ('688a1cc0-0007', 34.0, 3.4, 54, 560)], chip='🧊 Tawa 3D · Geometría'),
 dict(id='empresas', voz='Para empresas: software a medida, sistemas grandes y automatizaciones.',
      sub='Para empresas: software a medida, sistemas grandes y automatizaciones.', titulo='Para *empresas*', tipo='lista',
      items=['🏢 Software a medida', '🧩 Sistemas grandes', '⚙️ Automatizaciones', '🤖 Inteligencia artificial']),
 dict(id='emprende', voz='Para emprendedores: apps de finanzas, cotizadores y catálogos.',
      sub='Para emprendedores: apps de finanzas, cotizadores y catálogos.', titulo='Para *emprendedores*', tipo='lista',
      items=['💰 Apps de finanzas', '🧮 Cotizadores', '🛒 Catálogos y tiendas', '🌐 Páginas web']),
 dict(id='mundo', voz='Ayudamos a empresas de cualquier parte del mundo.',
      sub='Ayudamos a empresas de cualquier parte del mundo 🌎', titulo='Empresas de *todo el mundo*', tipo='mundo',
      items=['🇵🇪 Perú', '🇲🇽 México', '🇨🇴 Colombia', '🇦🇷 Argentina', '🇨🇱 Chile', '🇪🇸 España', '🇺🇸 EE. UU.', '🇪🇨 Ecuador']),
]
if MODO == 'estados':
    ESCENAS.append(dict(id='cta', voz='La reunión y la demo son gratis. Escribime al más cincuenta y uno, nueve nueve tres, ocho nueve cinco, nueve cuatro seis.',
      sub='La reunión y la demo son GRATIS. Escribime 👇', titulo='Tu app, *a tu medida*', tipo='cta'))
else:
    ESCENAS.append(dict(id='cta', voz='La reunión y la demo son gratis. Comentá APP o escribinos desde el link de la descripción.',
      sub='La reunión y la demo son GRATIS. Comentá APP 💬', titulo='Tu app, *a tu medida*', tipo='cta_redes'))


def tiempos():
    voz = fab.asegurar_voz()
    t = 0.0
    for i, e in enumerate(ESCENAS):
        import hashlib
        w = os.path.join(VOZ_DIR, hashlib.md5(e['voz'].encode()).hexdigest()[:12] + '.wav')
        if not os.path.exists(w):
            fab.decir(voz, e['voz'], w)
        with wave.open(w) as f:
            d = f.getnframes() / f.getframerate()
        e['wav'] = w; e['ini'] = round(t, 3); e['voz_ini'] = round(t + 0.1, 3); e['voz_dur'] = round(d, 3)
        t += 0.1 + d + (0.9 if e['id'] == 'cta' else 0.25)
        e['fin'] = round(t, 3)
    return round(t + 0.4, 3)


def pista_voz(total):
    sr = 44100; p = np.zeros(int(total * sr) + sr, dtype=np.float32)
    for e in ESCENAS:
        with wave.open(e['wav']) as w:
            a = np.frombuffer(w.readframes(w.getnframes()), dtype=np.int16).astype(np.float32) / 32768
        i = int(e['voz_ini'] * sr); p[i:i + len(a)] += a[:len(p) - i]
    out = os.path.join(TMP, 'voz.wav')
    with wave.open(out, 'wb') as w:
        w.setnchannels(1); w.setsampwidth(2); w.setframerate(sr); w.writeframes((np.clip(p, -1, 1) * 32767).astype(np.int16).tobytes())
    return out


def clips():
    """Un segmento por escena con clip: tramos de la fuente, ajustados a la duración de la escena, con zoom lento."""
    segs = []
    for k, e in enumerate(ESCENAS):
        if 'clip' not in e: continue
        dur = e['fin'] - e['ini']
        partes = []
        total_src = sum(c[2] for c in e['clip'])
        for j, (f, s, d, top, *fx) in enumerate(e['clip']):
            dd = dur * d / total_src  # tiempo en pantalla de este tramo
            speed = d / dd
            o = os.path.join(TMP, f'c{k}_{j}.mp4')
            H0 = 690 - top; W0 = int(H0 * CLIP['w'] / CLIP['h']) // 2 * 2
            cx = fx[0] if fx else 640; x0 = max(0, min(1280 - W0, int(cx - W0 / 2)))
            vf = (f"crop={W0}:{H0}:{x0}:{top},setpts=PTS/{speed:.4f},fps={FPS},"
                  f"scale=w='{CLIP['w']}*(1+0.10*t/{dd:.3f})':h=-2:eval=frame,crop={CLIP['w']}:{CLIP['h']},setsar=1")
            subprocess.run(['ffmpeg', '-loglevel', 'error', '-y', '-ss', str(s), '-t', str(d), '-i', U + f + '.mp4', '-vf', vf,
                            '-t', f'{dd:.3f}', '-an', '-c:v', 'libx264', '-preset', 'veryfast', '-crf', '16', '-pix_fmt', 'yuv420p', o], check=True)
            partes.append(o)
        lst = os.path.join(TMP, f'c{k}.txt'); open(lst, 'w').write(''.join(f"file '{p}'\n" for p in partes))
        o = os.path.join(TMP, f'c{k}.mp4')
        subprocess.run(['ffmpeg', '-loglevel', 'error', '-y', '-f', 'concat', '-safe', '0', '-i', lst, '-c', 'copy', o], check=True)
        segs.append((o, e['ini'], e['fin']))
    return segs


def main():
    total = tiempos()
    print('duración', total)
    json.dump({'total': total, 'escenas': ESCENAS, 'clip': CLIP, 'marca': M}, open(os.path.join(AQUI, '_timeline.json'), 'w'), ensure_ascii=False)
    fondo = os.path.join(TMP, 'fondo.png')
    html = open(os.path.join(AQUI, 'fondo.html')).read().replace('34,211,238', M['c1rgb']).replace('139,92,246', M['c2rgb']).replace('240,171,252', M['c3rgb']).replace('#070b18', M['bg'])
    open(os.path.join(TMP, 'fondo.html'), 'w').write(html)
    subprocess.run(['node', '-e', "const {chromium}=require('playwright');(async()=>{const b=await chromium.launch();const p=await b.newPage({viewport:{width:1080,height:1920}});await p.goto('file://'+process.argv[1]);await p.screenshot({path:process.argv[2]});await b.close()})()", os.path.join(TMP, 'fondo.html'), fondo], check=True)
    voz = pista_voz(total)
    mus = os.path.join(TMP, 'musica.wav'); fab.musica(total, MARCA_ID + '-servicios', mus)
    segs = clips()
    frames = os.path.join(TMP, 'frames'); os.makedirs(frames, exist_ok=True)
    subprocess.run(['node', os.path.join(AQUI, 'render.cjs'), os.path.join(AQUI, 'overlay.html'), str(total), frames, str(FPS)], check=True)
    # composición
    ins = ['-loop', '1', '-framerate', str(FPS), '-i', fondo]
    for s in segs: ins += ['-i', s[0]]
    ins += ['-framerate', str(FPS), '-i', os.path.join(frames, '%05d.png'), '-i', voz, '-i', mus]
    fc = []; last = '0:v'
    for i, (_, a, b) in enumerate(segs):
        fc.append(f"[{i + 1}:v]setpts=PTS-STARTPTS+{a}/TB[s{i}];[{last}][s{i}]overlay={CLIP['x']}:{CLIP['y']}:enable='between(t,{a},{b})':eof_action=pass[b{i}]")
        last = f'b{i}'
    no = len(segs) + 1
    fc.append(f"[{last}][{no}:v]overlay=0:0:shortest=0[v]")
    fc.append(f"[{no + 2}:a]volume=0.30[m];[{no + 1}:a]asplit=2[v1][v2];[m][v2]sidechaincompress=threshold=0.04:ratio=6:attack=20:release=300[md];[v1][md]amix=inputs=2:duration=first:normalize=0,loudnorm=I=-14:TP=-1.2[a]")
    final = os.path.join(OUT, f"{M['archivo']}-servicios-{'tiktok-instagram' if MODO == 'redes' else 'estados-whatsapp'}.mp4")
    subprocess.run(['ffmpeg', '-loglevel', 'error', '-y'] + ins + ['-filter_complex', ';'.join(fc), '-map', '[v]', '-map', '[a]',
                    '-t', str(total), '-c:v', 'libx264', '-preset', 'medium', '-crf', '19', '-pix_fmt', 'yuv420p', '-r', str(FPS),
                    '-ar', '48000', '-ac', '2', '-c:a', 'aac', '-b:a', '160k', '-movflags', '+faststart', final], check=True)
    print('✅', final)


if __name__ == '__main__':
    main()
