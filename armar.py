"""Arma index.html a partir de fuente/: mete los datos, las fotos y los logos dentro de la página."""
import json, base64, os, re, html, io, unicodedata
from PIL import Image, ImageDraw

def b64(p, m):
    return 'data:%s;base64,%s' % (m, base64.b64encode(open(p, 'rb').read()).decode())

def slug(nombre):
    """'Qaed al fursan (negro)' → 'qaed-al-fursan-negro': sin tildes, minúsculas, guiones"""
    s = ''.join(c for c in unicodedata.normalize('NFD', nombre) if not unicodedata.combining(c)).lower()
    return re.sub(r'[^a-z0-9]+', '-', s).strip('-') or 'perfume'

d = json.load(open('fuente/data.json', encoding='utf8'))
# cada perfume tiene su dirección ?perfume=<slug>; si dos nombres dan el mismo slug, el segundo lleva -2
slugs = []
for p in d:
    base = s = slug(p['n']); k = 2
    while s in slugs:
        s = '%s-%d' % (base, k); k += 1
    slugs.append(s)
MIME = {'avif': 'image/avif', 'jpg': 'image/jpeg', 'png': 'image/png', 'webp': 'image/webp'}
data = [dict(i=i, slug=slugs[i], s=p['s'], n=p['n'], b=p.get('b', ''), c=p['c'], t=p['t'], notes=p['notes'],
             fam=p.get('fam', []), ing=p.get('ing', ''), est=p.get('est', []),
             sal=p.get('sal', []), cor=p.get('cor', []), fon=p.get('fon', []),
             desc=p.get('desc', ''), acc=p.get('acc', [])) for i, p in enumerate(d)]
imgs = {i: b64('fuente/fotos/' + p['foto'], MIME[p['foto'].rsplit('.', 1)[1]]) for i, p in enumerate(d) if p.get('foto')}
t = open('fuente/plantilla.html', encoding='utf8').read()
t = (t.replace('__LOGO__', b64('fuente/logo.png', 'image/png'))
      .replace('__DATA__', json.dumps(data, ensure_ascii=False))
      .replace('__IMGS__', json.dumps(imgs)))
# logos de marcas: fuente/logos/<nombre>.png se usa en la plantilla como __BRAND_<nombre>__
for f in sorted(os.listdir('fuente/logos')):
    if f.endswith('.png'):
        t = t.replace('__BRAND_%s__' % f[:-4], b64('fuente/logos/' + f, 'image/png'))

# vista previa al compartir el link (WhatsApp, Instagram, X): og.png vive aparte en la raíz del repo, con URL absoluta
SITIO = 'https://mateocipres.github.io/griyata-web/'
HEAD = """<!doctype html>
<html lang="es">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1, viewport-fit=cover">
<meta name="description" content="Perfumes árabes originales. Catálogo con precios y pedidos por WhatsApp. Retiro en Malabrigo, Santa Fe.">
<meta property="og:title" content="Griyata Parfums">
<meta property="og:description" content="Perfumes árabes originales. Catálogo con precios y pedidos por WhatsApp.">
<meta property="og:type" content="website">
<meta property="og:site_name" content="Griyata Parfums">
<meta property="og:locale" content="es_AR">
<meta property="og:url" content="__SITIO__">
<meta property="og:image" content="__SITIO__og.png">
<meta property="og:image:secure_url" content="__SITIO__og.png">
<meta property="og:image:type" content="image/png">
<meta property="og:image:width" content="1200">
<meta property="og:image:height" content="630">
<meta property="og:image:alt" content="Logo de Griyata Parfums sobre fondo bordó">
<meta name="twitter:card" content="summary_large_image">
<meta name="twitter:title" content="Griyata Parfums">
<meta name="twitter:description" content="Perfumes árabes originales. Catálogo con precios y pedidos por WhatsApp.">
<meta name="twitter:image" content="__SITIO__og.png">
<meta name="twitter:image:alt" content="Logo de Griyata Parfums sobre fondo bordó">
<meta name="theme-color" content="#892325">
<style>:root{padding-top:env(safe-area-inset-top,0px);padding-bottom:env(safe-area-inset-bottom,0px)}body{margin:0}img{max-width:100%}[hidden]{display:none!important}</style>
""".replace('__SITIO__', SITIO)

# la plantilla empieza con <title>, los <link> y el <style>: eso va en <head>; el resto en <body>
cut = t.index('</style>') + len('</style>')
page = HEAD + t[:cut] + '\n</head>\n<body>\n' + t[cut:] + '\n</body>\n</html>\n'
open('index.html', 'w', encoding='utf8').write(page)
print(len(page) // 1024, 'KB')

# ---------- una página por perfume: perfume/<slug>.html ----------
# GitHub Pages no puede cambiar la vista previa según ?perfume=, así que el botón Compartir usa esta página:
# trae su propio título, descripción e imagen para WhatsApp/Instagram y lleva enseguida a ?perfume=<slug>.
# Las páginas de perfumes que salen del catálogo no se borran: así un link ya compartido sigue andando
# y la página muestra el aviso de "no disponible".
DESC_SITIO = 'Perfumes árabes originales. Catálogo con precios y pedidos por WhatsApp.'
VINO = (0x89, 0x23, 0x25)


def escribir(ruta, contenido):
    """escribe solo si cambió, para que el robot no suba archivos iguales"""
    if not os.path.exists(ruta) or open(ruta, 'rb').read() != contenido:
        open(ruta, 'wb').write(contenido)


def imagen_og(foto):
    """1200×630: el frasco (foto sin fondo) centrado sobre el bordó"""
    lienzo = Image.new('RGB', (1200, 630), VINO)
    frasco = Image.open('fuente/fotos/' + foto).convert('RGBA')
    escala = min(1000 / frasco.width, 560 / frasco.height)
    frasco = frasco.resize((round(frasco.width * escala), round(frasco.height * escala)), Image.LANCZOS)
    lienzo.paste(frasco, ((1200 - frasco.width) // 2, (630 - frasco.height) // 2), frasco)
    salida = io.BytesIO()
    lienzo.save(salida, 'JPEG', quality=86, optimize=True)
    return salida.getvalue()


def imagen_sitio():
    """og.png, la vista previa del link del sitio: el logo en crema sobre el bordó, con el marco fino de siempre"""
    crema = (0xFF, 0xF9, 0xF2)
    lienzo = Image.new('RGBA', (1200, 630), VINO + (255,))
    marco = Image.new('RGBA', (1200, 630), (0, 0, 0, 0))
    ImageDraw.Draw(marco).rectangle((28, 28, 1171, 601), outline=crema + (70,), width=1)
    lienzo = Image.alpha_composite(lienzo, marco)
    logo = Image.open('fuente/logo.png').convert('RGBA')
    x0, y0, x1, y1 = logo.getchannel('A').getbbox()
    logo = logo.crop((x0, y0, x1, y1))
    escala = 795 / logo.width
    logo = logo.resize((round(logo.width * escala), round(logo.height * escala)), Image.LANCZOS)
    pintado = Image.new('RGBA', logo.size, crema + (255,))
    pintado.putalpha(logo.getchannel('A'))
    lienzo.alpha_composite(pintado, ((1200 - logo.width) // 2, (630 - logo.height) // 2))
    salida = io.BytesIO()
    lienzo.convert('RGB').save(salida, 'PNG', optimize=True)
    return salida.getvalue()


escribir('og.png', imagen_sitio())


FICHA = """<!doctype html>
<html lang="es">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>__TITULO__</title>
<meta name="description" content="__DESC__">
<link rel="canonical" href="__SITIO__?perfume=__SLUG__">
<meta property="og:title" content="__TITULO__">
<meta property="og:description" content="__DESC__">
<meta property="og:type" content="website">
<meta property="og:site_name" content="Griyata Parfums">
<meta property="og:locale" content="es_AR">
<meta property="og:url" content="__SITIO__perfume/__SLUG__.html">
<meta property="og:image" content="__SITIO____IMG__">
<meta property="og:image:secure_url" content="__SITIO____IMG__">
<meta property="og:image:type" content="__TIPO__">
<meta property="og:image:width" content="1200">
<meta property="og:image:height" content="630">
<meta property="og:image:alt" content="__ALT__">
<meta name="twitter:card" content="summary_large_image">
<meta name="twitter:title" content="__TITULO__">
<meta name="twitter:description" content="__DESC__">
<meta name="twitter:image" content="__SITIO____IMG__">
<meta name="theme-color" content="#892325">
<meta http-equiv="refresh" content="0; url=../?perfume=__SLUG__">
<script>location.replace("../?perfume=__SLUG__")</script>
<style>body{margin:0;padding:24px;background:#250202;color:#FFF9F2;font-family:Montserrat,Arial,sans-serif}a{color:#FFF9F2}</style>
</head>
<body><p><a href="../?perfume=__SLUG__">__NOMBRE__</a></p></body>
</html>
"""

os.makedirs('perfume', exist_ok=True)
for p, s in zip(d, slugs):
    if p.get('foto'):
        escribir('perfume/%s.jpg' % s, imagen_og(p['foto']))
        img, tipo, alt = 'perfume/%s.jpg' % s, 'image/jpeg', 'Frasco de ' + p['n']
    else:
        img, tipo, alt = 'og.png', 'image/png', 'Logo de Griyata Parfums sobre fondo bordó'
    titulo = p['n'] + (' · ' + p['b'] if p.get('b') else '') + ' · Griyata Parfums'
    reemplazos = {'__TITULO__': titulo, '__DESC__': p.get('desc') or DESC_SITIO, '__ALT__': alt, '__NOMBRE__': p['n'],
                  '__SITIO__': SITIO, '__SLUG__': s, '__IMG__': img, '__TIPO__': tipo}
    pagina = FICHA
    for k in ('__TITULO__', '__DESC__', '__ALT__', '__NOMBRE__'):
        pagina = pagina.replace(k, html.escape(reemplazos[k]))
    for k in ('__SITIO__', '__SLUG__', '__IMG__', '__TIPO__'):
        pagina = pagina.replace(k, reemplazos[k])
    escribir('perfume/%s.html' % s, pagina.encode('utf8'))
print(len(d), 'páginas de perfume')
