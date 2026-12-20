"""Actualiza la biblioteca de cartas desde myl.cl (formato Primer Bloque).
Genera biblioteca.js (todas las versiones: artes alternativos, reworks, promos) y descarga
las miniaturas que falten en vimg/. Lo usa la GitHub Action .github/workflows/biblioteca.yml,
y también se puede ejecutar a mano:  python tools/biblioteca.py
Requiere: pip install requests pillow
"""
import json, os, re, sys, time, datetime, io
import requests
from PIL import Image

RAIZ = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
API = 'https://myl.cl/api/cards?format=PRIMER-BLOQUE&limit=500&offset={}'
IMG = 'https://myl.cl/images/thumbs/{}'
H = {'Referer': 'https://myl.cl/biblioteca', 'User-Agent': 'myl-pb-app/1.0'}

def main():
    cartas, off = [], 0
    while True:
        r = requests.get(API.format(off), headers=H, timeout=60); r.raise_for_status(); j = r.json()
        cartas += j['cards']; off += j['limit']
        if off >= j['total'] or not j['cards']: break
        time.sleep(0.5)
    out = []
    for c in cartas:
        img = re.sub(r'\.[a-zA-Z]+$', '.webp', (c.get('image') or '').split('/')[-1]) if c.get('image') else ''
        out.append({'p': c['printingId'], 'id': c['cardId'], 'n': c['name'].strip(), 'ty': c['type'] or '', 'r': c['race'] or '',
                    'c': '' if c['cost'] is None else str(c['cost']), 'fz': '' if c['strength'] is None else str(c['strength']),
                    'h': (c['ability'] or '').strip(), 'ed': c['edition']['name'], 'ra': c['rarity'] or '', 'cod': c['code'] or '',
                    'il': c['illustrator'] or '', 'ep': (c['epicText'] or '').strip(), 'img': img})
    os.makedirs(os.path.join(RAIZ, 'vimg'), exist_ok=True)
    nuevas = 0
    for c in out:
        f = c['img']
        if not f: continue
        dst = os.path.join(RAIZ, 'vimg', f)
        if os.path.exists(dst): continue
        try:
            r = requests.get(IMG.format(f), headers=H, timeout=30)
            if r.status_code != 200 or not r.headers.get('content-type', '').startswith('image'):
                r = requests.get('https://myl.cl/images/' + f, headers=H, timeout=30)
            im = Image.open(io.BytesIO(r.content)).convert('RGB'); im.thumbnail((200, 287))
            im.save(dst, 'WEBP', quality=55, method=6); nuevas += 1; time.sleep(0.15)
        except Exception as e:
            print('sin imagen', f, e); c['img'] = ''
    hoy = datetime.datetime.utcnow().strftime('%Y-%m-%d')
    with open(os.path.join(RAIZ, 'biblioteca.js'), 'w', encoding='utf-8') as fh:
        fh.write('window.MYL_BIBLIO_FECHA=' + json.dumps(hoy) + ';window.MYL_BIBLIO=' + json.dumps(out, ensure_ascii=False, separators=(',', ':')) + ';')
    vj = os.path.join(RAIZ, 'version.json')
    try: v = json.load(open(vj, encoding='utf-8'))
    except Exception: v = {}
    if nuevas or '--forzar' in sys.argv:
        v['v'] = datetime.datetime.utcnow().strftime('%Y.%m.%d-%H%M'); v['nota'] = f'Biblioteca myl.cl actualizada ({len(out)} versiones, {nuevas} imágenes nuevas)'
        json.dump(v, open(vj, 'w', encoding='utf-8'), ensure_ascii=False)
    print(f'{len(out)} versiones, {nuevas} imágenes nuevas')

if __name__ == '__main__':
    main()
