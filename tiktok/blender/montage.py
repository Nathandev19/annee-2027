# Montage : images rendues + sous-titres (1 mot, minuscules, blanc contour noir) + titre d'accroche + son.
# python3 montage.py IMAGES_DIR MINUTAGE.json SON.wav SORTIE.mp4 [FPS] [TITRE] [FIN_TITRE]
import sys, os, json, glob, subprocess, tempfile
from PIL import Image, ImageDraw, ImageFont
src, minu, son, out = sys.argv[1:5]
fps = int(sys.argv[5]) if len(sys.argv) > 5 else 24
titre = sys.argv[6] if len(sys.argv) > 6 else ''
fin_titre = float(sys.argv[7]) if len(sys.argv) > 7 else 2.6
F = os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', 'studio3d', 'fonts', 'Montserrat.ttf')
def police(t):
    f = ImageFont.truetype(F, t)
    try: f.set_variation_by_name('ExtraBold')
    except Exception: pass
    return f
fm, ft = police(84), police(74)
MODE = os.environ.get('SOUS', 'phrase')  # 'phrase' : 2 à 4 mots comme Moussa City ; 'mot' : 1 mot
M = json.load(open(minu)); mots = M['mots']
# groupes de 2 à 4 mots, coupés à la ponctuation
GROUPES = []; g = []
for m in mots:
    g.append(m)
    if len(g) >= 4 or m['mot'][-1:] in '.,;:!?…' or (len(g) >= 3 and len(m['mot']) > 6): GROUPES.append(g); g = []
if g: GROUPES.append(g)
def groupe_a(t):
    for i, g in enumerate(GROUPES):
        fin = GROUPES[i + 1][0]['a'] if i + 1 < len(GROUPES) else g[-1]['b'] + 0.4
        if g[0]['a'] <= t < fin: return ' '.join(x['mot'] for x in g)
    return ''
imgs = sorted(glob.glob(os.path.join(src, '*.jpg')))
tmp = tempfile.mkdtemp()
def mot_a(t):
    for m in mots:
        if m['a'] <= t < max(m['b'], m['a'] + 0.12) + 0.08: return m['mot']
    return ''
def texte_centre(d, y, txt, f, fill='white', stroke=10):
    w = d.textlength(txt, font=f); d.text(((1080 - w) / 2, y), txt, font=f, fill=fill, stroke_width=stroke, stroke_fill='black')
from PIL import ImageFilter
def ombre_texte(im, y, txt):
    calque = Image.new('RGBA', im.size, (0, 0, 0, 0)); dc = ImageDraw.Draw(calque)
    w = dc.textlength(txt, font=fm); x = (1080 - w) / 2
    dc.text((x, y + 4), txt, font=fm, fill=(0, 0, 0, 200)); calque = calque.filter(ImageFilter.GaussianBlur(6))
    dc = ImageDraw.Draw(calque); dc.text((x, y), txt, font=fm, fill='white', stroke_width=2, stroke_fill=(0, 0, 0, 120))
    im.paste(calque, (0, 0), calque)
for i, p in enumerate(imgs):
    t = i / fps
    im = Image.open(p).convert('RGB').resize((1080, 1920), Image.LANCZOS); d = ImageDraw.Draw(im)
    if titre and t < fin_titre: pass  # pas de sous-titre sous le titre d'accroche
    elif MODE == 'mot':
        m = mot_a(t).strip('.,;:!?…«»" \u00a0').lower()
        if m: texte_centre(d, 1180, m, fm)
    else:
        txt = groupe_a(t).replace('\u00a0', ' ')
        if txt:
            lignes, cur = [], ''
            for w in txt.split():
                if d.textlength((cur + ' ' + w).strip(), font=fm) > 900: lignes.append(cur); cur = w
                else: cur = (cur + ' ' + w).strip()
            lignes.append(cur); y = 1120
            for l in lignes: texte_centre(d, y, l, fm, 'white', 0) if False else ombre_texte(im, y, l); y += 100
            d = ImageDraw.Draw(im)
    if titre and t < fin_titre:
        y = 300
        for ligne in titre.split('|'): texte_centre(d, y, ligne, ft, '#ffffff', 12); y += 92
    im.save(f'{tmp}/{i:05d}.jpg', quality=92)
subprocess.run(['ffmpeg', '-y', '-v', 'error', '-framerate', str(fps), '-i', f'{tmp}/%05d.jpg', '-i', son, '-c:v', 'libx264', '-pix_fmt', 'yuv420p', '-crf', '20',
                '-c:a', 'aac', '-b:a', '160k', '-shortest', out], check=True)
print('ok', out, len(imgs), 'images')
