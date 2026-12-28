#!/usr/bin/env python3
"""Genera las páginas de episodios, invitados, territorios y colaboraciones,
el sitemap y el enlazado de los artículos. Se puede ejecutar las veces que haga falta.

Al añadir un episodio a episodios/data.json incluye también "slug" e "invitado",
y ejecuta desde la raíz:  python3 tools/generar.py
"""
import glob, html, json, os, re, shutil
os.chdir(os.path.join(os.path.dirname(os.path.abspath(__file__)), '..'))
WEB = 'https://mentes404.studio'
INV = 'Personas-que-hemos-invitado-al-Podcast'
E = html.escape
SHOW = {'@type': 'PodcastSeries', 'name': 'Mentes404', 'url': WEB + '/'}
ORG = {'@type': 'Organization', 'name': 'Mentes404', 'url': WEB + '/', 'logo': WEB + '/favicon.png'}

TEMAS = {
 'think': ('THINK', 'Podcast de psicología, aprendizaje y pensamiento crítico',
  'Cómo aprendemos, por qué cuesta concentrarse y qué hay de cierto en lo que nos cuentan sobre la mente.',
  'Entrevistas sobre psicología, hábitos de estudio y pensamiento crítico: cómo aprender mejor, TDAH, autoayuda y más.'),
 'tech': ('TECH', 'Podcast de inteligencia artificial y tecnología',
  'Qué puede hacer la inteligencia artificial, dónde falla y cómo es trabajar en tecnología, contado por quienes se dedican a ello.',
  'Entrevistas sobre inteligencia artificial, programación y futuro de la tecnología: IA para estudiantes, riesgos, carrera y negocio.'),
 'planet': ('PLANET', 'Podcast de ciencia, historia y divulgación',
  'Naturaleza, historia, ciencia y culturas: conversaciones para entender de dónde viene el mundo que tenemos delante.',
  'Entrevistas de divulgación científica, historia y cultura: de la nanotecnología al Imperio Romano y la observación de la naturaleza.'),
 'move': ('MOVE', 'Podcast de emprendimiento y desarrollo profesional',
  'Personas que han montado algo, han cambiado de rumbo o han llevado su disciplina al límite, y lo que aprendieron por el camino.',
  'Entrevistas a emprendedores y profesionales: reinventarse profesionalmente, marketing, finanzas personales, hábitos y deporte.'),
}

def leer(p): return open(p, encoding='utf-8').read()
def escribir(p, t):
    os.makedirs(os.path.dirname(p) or '.', exist_ok=True)
    open(p, 'w', encoding='utf-8').write(t)
def yt(u):
    m = re.search(r'(?:youtu\.be/|embed/|[?&]v=)([\w-]{11})', u); return m and m.group(1)
def recorta(t, n=155):
    t = ' '.join(t.split())
    return t if len(t) <= n else t[:n].rsplit(' ', 1)[0].rstrip(' ,.:;') + '…'
def titulo(e):
    t = re.split(r' \| ', e['titulo'])[0]
    t = re.sub(r'\s*#\d+\s*$', '', re.split(r' [-–] ', t)[0])
    return t.split(', ' + e['invitado'])[0].strip()
def img(e): return e['imagen'].replace('../', '/')
def url_ep(e): return f"/episodios/{e['slug']}/"
def parrafos(t):
    out = []
    for bloque in re.split(r'\n+', t.strip()):
        cur = ''
        for f in re.split(r'(?<=[.!?])\s+(?=[A-ZÁÉÍÓÚÑ¿¡])', bloque):
            if cur and len(cur) + len(f) > 330: out.append(cur); cur = ''
            cur = (cur + ' ' + f).strip()
        if cur: out.append(cur)
    return '\n'.join(f'<p>{E(p)}</p>' for p in out)
def ld(*xs): return ''.join('<script type="application/ld+json">' + json.dumps({'@context': 'https://schema.org', **x}, ensure_ascii=False).replace('</', '<\\/') + '</script>\n' for x in xs)
def ld_migas(ms): return {'@type': 'BreadcrumbList', 'itemListElement': [{'@type': 'ListItem', 'position': i + 1, 'name': n, 'item': WEB + u} for i, (n, u) in enumerate(ms)]}
def chips(cats): return '<div class="pilares">' + ''.join(f'<a class="pilar {c}" href="/temas/{c}/">{TEMAS[c][0]}</a>' for c in cats if c in TEMAS) + '</div>'
def ficha(e): return f'<a class="ficha" href="{url_ep(e)}"><img src="{img(e)}" alt="" loading="lazy" width="640" height="360"><div><small>Episodio {e["numero"]} · {E(e["invitado"])}</small><h3>{E(titulo(e))}</h3></div></a>'

inicio = leer('index.html')
FOOTER = re.search(r'<footer.*?</footer>', inicio, re.S).group(0)
def pagina(path, tit, desc, cuerpo, datos, imagen='/favicon.png', activo='', ancho='', tipo='website'):
    nav = [('Inicio', '/'), ('Episodios', '/episodios/'), ('Invitados', f'/{INV}/'), ('Blog', '/blog/'), ('Contacto', '/contacto/')]
    a = ''.join(f'<a href="{u}" class="menu-text{" active" if n == activo else ""}">{n}</a>' for n, u in nav)
    b = ''.join(f'<li><a class="dropdown-item" href="{u}">{n}</a></li>' for n, u in nav)
    u = WEB + path
    escribir(path.strip('/') + '/index.html', f'''<!DOCTYPE html>
<html lang="es">
<head>
<meta charset="UTF-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>{E(tit)}</title>
<meta name="description" content="{E(desc)}">
<link rel="canonical" href="{u}">
<meta property="og:type" content="{tipo}"><meta property="og:site_name" content="Mentes404"><meta property="og:locale" content="es_ES">
<meta property="og:title" content="{E(tit)}"><meta property="og:description" content="{E(desc)}">
<meta property="og:url" content="{u}"><meta property="og:image" content="{WEB}{imagen}">
<meta name="twitter:card" content="summary_large_image">
<link rel="icon" type="image/png" href="/favicon.png">
<link href="https://cdn.jsdelivr.net/npm/bootstrap@5.3.3/dist/css/bootstrap.min.css" rel="stylesheet">
<link href="https://cdn.jsdelivr.net/npm/bootstrap-icons@1.10.5/font/bootstrap-icons.css" rel="stylesheet">
<link rel="stylesheet" href="/style.css">
<link rel="stylesheet" href="/paginas.css">
{ld(*datos)}</head>
<body>
<header>
<a href="/" class="logo-btn"><span style="color:#EEE7D5">Mentes</span>404</a>
<nav class="d-none d-md-flex">{a}</nav>
<div class="dropdown d-md-none">
<button class="btn border-0 bg-transparent p-0 text-white" type="button" data-bs-toggle="dropdown" aria-expanded="false" aria-label="Abrir menú"><i class="bi bi-list fs-2"></i></button>
<ul class="dropdown-menu dropdown-menu-end">{b}</ul>
</div>
</header>
<main class="pg {ancho}">
{cuerpo}
</main>
{FOOTER}
<script src="https://cdn.jsdelivr.net/npm/bootstrap@5.3.3/dist/js/bootstrap.bundle.min.js"></script>
<script>document.querySelectorAll('.video[data-yt]').forEach(v=>v.addEventListener('click',ev=>{{ev.preventDefault();const f=document.createElement('iframe');f.src='https://www.youtube-nocookie.com/embed/'+v.dataset.yt+'?autoplay=1';f.allow='autoplay; encrypted-media; picture-in-picture';f.allowFullscreen=true;f.title=v.getAttribute('aria-label');const d=document.createElement('div');d.className='video';d.append(f);v.replaceWith(d)}}))</script>
</body>
</html>
''')
    RUTAS.append(path)
def migas(ms, fin): return '<nav class="migas" aria-label="Ruta de navegación">' + ' / '.join(f'<a href="{u}">{n}</a>' for n, u in ms) + f' / <span aria-current="page">{E(fin)}</span></nav>'

RUTAS = ['/', '/episodios/', f'/{INV}/', '/blog/', '/contacto/']
todos = json.loads(leer('episodios/data.json'))['episodios']
eps = [e for e in todos if e.get('slug') and e.get('invitado')]
for e in todos:
    if e not in eps: print(f"AVISO: el episodio {e['numero']} no tiene slug o invitado; se queda sin página propia")
gente = json.loads(leer(f'{INV}/invitados.json'))
por_slug = {g['slug']: g for g in gente if g.get('slug')}
arts = {}
for f in sorted(glob.glob('blog/articulos/*/index.html')):
    t = leer(f); arts[yt(re.search(r'class="podcast-links".*', t, re.S).group(0))] = f
art_de = {e['numero']: arts[yt(e['links']['youtube'])] for e in eps if yt(e['links']['youtube']) in arts}
def h1(t): return html.unescape(re.sub(r'<.*?>|\s+', ' ', re.search(r'<h1.*?>(.*?)</h1>', t, re.S).group(1))).strip()
def ficha_inv(e): return por_slug.get(e.get('invitado_slug'))

# --- Episodios
for e in eps:
    t, n, v = titulo(e), e['numero'], yt(e['links']['youtube'])
    g = ficha_inv(e)
    base = ' '.join(e['descripcion'].split())
    desc = recorta(base if len(base) > 135 else f"{base.rstrip('.')}. Episodio {n} de Mentes404 con {e['invitado']}.")
    ms = [('Inicio', '/'), ('Episodios', '/episodios/')]
    c = migas(ms, f'Episodio {n}') + chips(e['categorias']) + f'<h1>{E(t)}</h1>\n<p class="entradilla">Episodio {n}, con '
    c += (f'<a href="/invitados/{g["slug"]}/">{E(e["invitado"])}</a>' if g else E(e['invitado'])) + '</p>'
    c += f'<a class="video" data-yt="{v}" href="{E(e["links"]["youtube"])}" aria-label="Reproducir: {E(t)}"><img src="{img(e)}" alt="Miniatura del episodio {n}: {E(t)}" width="1280" height="720"><span class="play"><i class="bi bi-play-fill"></i></span></a>'
    c += '<div class="escuchar">' + ''.join(f'<a class="boton" href="{E(e["links"][k])}" target="_blank" rel="noopener"><i class="bi bi-{i}"></i> {nom}</a>' for k, i, nom in [('youtube', 'youtube', 'YouTube'), ('spotify', 'spotify', 'Spotify'), ('apple', 'mic', 'Apple Podcasts')] if e['links'].get(k)) + '</div>'
    c += '<h2>Sobre este episodio</h2>\n' + parrafos(e['descripcion'])
    if n in art_de:
        f = art_de[n]; c += f'<h2>Léelo en el blog</h2><p><a href="/{os.path.dirname(f)}/">{E(h1(leer(f)))}</a></p>'
    if g:
        c += f'<h2>Quién es {E(e["invitado"])}</h2><div class="persona"><img src="{g["imagen"].replace("../", "/")}" alt="{E(g["nombre"])}" loading="lazy" width="96" height="96"><div><h3>{E(g["nombre"])}</h3><p class="cargo">{E(g["titulo"])}</p><p>{E(recorta(g.get("bio_corta") or g.get("bio_completa", ""), 260))}</p><a href="/invitados/{g["slug"]}/">Ver su ficha</a></div></div>'
    otros = sorted((x for x in eps if x is not e), key=lambda x: (x['invitado'] != e['invitado'], x['categorias'][0] != e['categorias'][0], -len(set(x['categorias']) & set(e['categorias'])), abs(x['numero'] - n)))[:3]
    c += '<h2>Sigue escuchando</h2><div class="rejilla">' + ''.join(map(ficha, otros)) + '</div>'
    pagina(url_ep(e), f'{t} | Mentes404', desc, c, [
        {'@type': 'PodcastEpisode', 'name': t, 'episodeNumber': n, 'url': WEB + url_ep(e), 'description': desc, 'image': WEB + img(e), 'inLanguage': 'es', 'partOfSeries': SHOW, 'actor': {'@type': 'Person', 'name': e['invitado']}, 'sameAs': [x for x in e['links'].values() if x]},
        ld_migas(ms + [(f'Episodio {n}', url_ep(e))])], img(e), 'Episodios', 'pg-narrow')

# --- Invitados
for s, g in por_slug.items():
    suyos = [e for e in eps if e.get('invitado_slug') == s]
    bio = g.get('bio_completa') or g.get('bio_corta', '')
    im = g['imagen'].replace('../', '/')
    ms = [('Inicio', '/'), ('Invitados', f'/{INV}/')]
    red = [l for l in g.get('links', []) if l.get('url', '').startswith('http')]
    c = migas(ms, g['nombre']) + f'<img class="retrato" src="{im}" alt="{E(g["nombre"])}" width="150" height="150"><h1>{E(g["nombre"])}</h1><p class="entradilla">{E(g["titulo"])}</p>{parrafos(bio)}'
    if red: c += '<div class="escuchar">' + ''.join(f'<a class="boton" href="{E(l["url"])}" target="_blank" rel="noopener">{E(l["tipo"])}</a>' for l in red) + '</div>'
    c += f'<h2>{"Su episodio" if len(suyos) == 1 else "Sus episodios"} en Mentes404</h2><div class="rejilla">' + ''.join(map(ficha, suyos)) + '</div>'
    la = [art_de[e['numero']] for e in suyos if e['numero'] in art_de]
    if la: c += '<h2>En el blog</h2><ul>' + ''.join(f'<li><a href="/{os.path.dirname(f)}/">{E(h1(leer(f)))}</a></li>' for f in la) + '</ul>'
    pagina(f'/invitados/{s}/', f'{g["nombre"]}: biografía y entrevista | Mentes404', recorta(f'{g["titulo"].rstrip(".")}. {bio}'), c, [
        {'@type': 'Person', 'name': g['nombre'], 'description': g['titulo'], 'image': WEB + im, 'url': f'{WEB}/invitados/{s}/', 'sameAs': [l['url'] for l in red]},
        ld_migas(ms + [(g['nombre'], f'/invitados/{s}/')])], im, 'Invitados', 'pg-narrow', 'profile')

# --- Territorios
for k, (nom, h, intro, desc) in TEMAS.items():
    # primero los episodios cuyo territorio principal es este
    suyos = sorted((e for e in eps if k in e['categorias']), key=lambda e: (e['categorias'][0] != k, -e['numero']))
    ms = [('Inicio', '/'), ('Episodios', '/episodios/')]
    c = migas(ms, nom) + f'<h1>{h}</h1><p class="entradilla">{intro}</p><h2>{len(suyos)} episodios de {nom}</h2><div class="rejilla">' + ''.join(map(ficha, suyos)) + '</div>'
    la = [art_de[e['numero']] for e in suyos if e['categorias'][0] == k and e['numero'] in art_de]
    if la: c += '<h2>Para leer</h2><ul>' + ''.join(f'<li><a href="/{os.path.dirname(f)}/">{E(h1(leer(f)))}</a></li>' for f in la) + '</ul>'
    c += '<h2>Otros territorios</h2>' + chips([x for x in TEMAS if x != k])
    pagina(f'/temas/{k}/', f'{h} | Mentes404 {nom}', desc, c, [
        {'@type': 'CollectionPage', 'name': h, 'description': desc, 'url': f'{WEB}/temas/{k}/', 'isPartOf': SHOW}, ld_migas(ms + [(nom, f'/temas/{k}/')])], img(suyos[0]), 'Episodios')

# --- Colaboraciones
MAIL = 'mailto:hola@mentes404.studio?subject=Participar%20en%20Mentes404'
REDES = [('YouTube', 'youtube', 'https://www.youtube.com/@mentes404'), ('Instagram', 'instagram', 'https://www.instagram.com/mentes404.studio/'), ('LinkedIn', 'linkedin', 'https://www.linkedin.com/company/mentes404/'), ('Spotify', 'spotify', 'https://open.spotify.com/show/6TCSSXnzYQJ874t88lXigb')]
c = migas([('Inicio', '/')], 'Colaboraciones') + f'''<h1>Colabora con Mentes404</h1>
<p class="entradilla">Mentes404 crece con la gente que lo escucha. Puedes participar en el podcast, proponer ideas o ayudar a que llegue a más personas.</p>
<div class="escuchar"><a class="boton lleno" href="{MAIL}">Escríbenos</a></div>
<h2>Participa en el podcast</h2>
<p>¿Sabes mucho de tu campo y tienes ganas de contarlo? Cuéntanos quién eres, a qué te dedicas y de qué te gustaría hablar.</p>
<h2>Propón invitados y temas</h2>
<p>Dinos a quién te gustaría escuchar, qué tema deberíamos tratar o qué pregunta le harías a un próximo invitado. Encaja todo lo que entre en nuestros cuatro territorios:</p>
{chips(TEMAS)}
<h2>Comparte nuestros Shorts</h2>
<p>Puedes subir Shorts y clips de Mentes404 a tus redes sin pedir permiso. Solo te pedimos que añadas el hashtag <strong>#mentes404</strong>.</p>
<h2>Síguenos y únete a la conversación</h2>
<p>Sigue a Mentes404, dale a me gusta a lo que te aporte y cuéntanos qué piensas en los comentarios. También si no estás de acuerdo.</p>
<div class="escuchar">{"".join(f'<a class="boton" href="{u}" target="_blank" rel="noopener"><i class="bi bi-{i}"></i> {n}</a>' for n, i, u in REDES)}</div>
<h2>¿Hablamos?</h2>
<p>Escríbenos a <a href="{MAIL}">hola@mentes404.studio</a>.</p>'''
pagina('/colaboraciones/', 'Colabora con Mentes404: participa, propón y comparte', 'Participa en Mentes404, propón invitados y temas, comparte nuestros Shorts con #mentes404 y únete a la conversación en redes.', c, [ld_migas([('Inicio', '/'), ('Colaboraciones', '/colaboraciones/')])], activo='Contacto', ancho='pg-narrow')

# --- Artículos: metadatos y enlaces (entre marcas, se regeneran)
def marca(t, nombre, contenido, antes):
    a, z = f'<!-- auto:{nombre} -->', f'<!-- /auto:{nombre} -->'
    t = re.sub(re.escape(a) + '.*?' + re.escape(z) + r'\n?', '', t, flags=re.S)
    return t.replace(antes, f'{a}\n{contenido}\n{z}\n{antes}', 1)
for e in eps:
    f = art_de.get(e['numero'])
    if not f: continue
    t = leer(f); u = f'{WEB}/{os.path.dirname(f)}/'
    desc = html.unescape(re.search(r'name="description"\s+content="(.*?)"', t, re.S).group(1)); h = h1(t)
    meta = f'<link rel="canonical" href="{u}">\n<meta property="og:type" content="article"><meta property="og:site_name" content="Mentes404">\n<meta property="og:title" content="{E(h)}"><meta property="og:description" content="{E(desc)}">\n<meta property="og:url" content="{u}"><meta property="og:image" content="{WEB}{img(e)}">\n<meta name="twitter:card" content="summary_large_image">\n<link rel="stylesheet" href="/paginas.css">\n'
    meta += ld({'@type': 'BlogPosting', 'headline': h, 'description': desc, 'image': WEB + img(e), 'url': u, 'inLanguage': 'es', 'author': ORG, 'publisher': ORG}, ld_migas([('Inicio', '/'), ('Blog', '/blog/'), (h, u[len(WEB):])])).strip()
    t = marca(t, 'meta', meta, '</head>')
    rel = sorted((x for x in eps if x is not e and x['numero'] in art_de), key=lambda x: (x['invitado'] != e['invitado'], x['categorias'][0] != e['categorias'][0], abs(x['numero'] - e['numero'])))[:2]
    li = [f'<li><a href="{url_ep(e)}">Ver el episodio {e["numero"]} completo</a></li>']
    if ficha_inv(e): li.append(f'<li><a href="/invitados/{e["invitado_slug"]}/">Quién es {E(e["invitado"])}</a></li>')
    li += [f'<li><a href="/{os.path.dirname(art_de[x["numero"]])}/">{E(h1(leer(art_de[x["numero"]])))}</a></li>' for x in rel]
    k = e['categorias'][0]; li.append(f'<li><a href="/temas/{k}/">Más conversaciones de {TEMAS[k][0]}</a></li>')
    t = marca(t, 'enlaces', '<section class="enlazado"><h2>Sigue explorando</h2><ul>' + ''.join(li) + '</ul></section>', '</main>')
    escribir(f, t); RUTAS.append(u[len(WEB):])

escribir('sitemap.xml', '<?xml version="1.0" encoding="UTF-8"?>\n<urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9">\n' + ''.join(f'<url><loc>{WEB}{r}</loc></url>\n' for r in RUTAS) + '</urlset>\n')
escribir('robots.txt', f'User-agent: *\nAllow: /\n\nSitemap: {WEB}/sitemap.xml\n')
print(len(eps), 'episodios,', len(por_slug), 'invitados,', len(art_de), 'artículos,', len(RUTAS), 'rutas')
