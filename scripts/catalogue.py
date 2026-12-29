#!/usr/bin/env python3
"""Construit uniquement le catalogue des exports vérifiés et inscrit au manifeste."""
import argparse
import base64
import hashlib
import html
import json
import re
from urllib.parse import quote
from pathlib import Path, PurePosixPath
from collections import defaultdict

ROOT = Path(__file__).resolve().parents[1]
DOCS = ROOT / 'docs'
LEVELS = ['CP','CE1','CE2','CM1','CM2','6e','5e','4e','3e','2de','1re','Terminale']

# Les vignettes réutilisent les octets déjà publiés dans les exports approuvés.
DOCUMENTS = {
    'atlas': 'cd71e6edea3f261d74dbed534294c34e9b3a7d7af206593c65ac1d7b1650af41',
    'temple': '3dcff8ab56297060d005b0705bdfd06bd8f0aa84ffe93a5bfc642749cb12232c',
}

def illustration(entry):
    kind = entry.get('preview')
    if kind in DOCUMENTS:
        content = (DOCS / entry['path']).read_text(encoding='utf-8')
        for image in re.finditer(r'data:image/webp;base64,([A-Za-z0-9+/=]+)', content):
            if hashlib.sha256(base64.b64decode(image[1])).hexdigest() == DOCUMENTS[kind]:
                if kind == 'atlas':
                    # Même projection et mêmes huit villes que la fiche de géographie.
                    cities = [(329.82,108.64),(302.61,213),(511.3,223.47),(36.54,225.41),
                              (402.06,392.57),(179.14,443.9),(261.78,518.87),(428.86,535.63)]
                    points = ''.join(f'<circle cx="{x}" cy="{y}" r="14"/>' for x,y in cities)
                    return (f'<svg viewBox="0 0 567.37 615.12" fill="#a0372a">'
                            f'<image href="{image[0]}" width="567.37" height="615.12"/>{points}</svg>')
                return f'<img alt="" src="{image[0]}">'
        raise ValueError(f'Illustration absente de la fiche {kind}')
    if kind == 'operation':
        return (ROOT / 'scripts/operation.svg').read_text(encoding='utf-8')
    if kind == 'products':
        return (ROOT / 'scripts/groupes.svg').read_text(encoding='utf-8')
    return html.escape(entry.get('mark', ''))

def collection_media(entries):
    """Les dessins et documents proviennent des mêmes exports que les exercices."""
    artwork, credits = {}, []
    font = None
    for entry in entries:
        page = (DOCS / entry['path']).read_text(encoding='utf-8')
        data = re.search(r'<script id="theme-art" type="application/json">(.*?)</script>', page)
        if not data:
            continue
        if not font:
            font = re.search(r'@font-face\{font-family:CollectionDisplay;[^}]+}', page)[0]
            license_text = re.search(r'<!-- Jost font license.*?-->', page, re.S)[0]
        images = json.loads(data[1])
        if 'const themeDocuments=' in page:
            photos = json.loads(re.search(r'^const PHOTOS=(.*);$', page, re.M)[1])
            keys = json.loads(re.search(r'^const themeDocuments=(.*);$', page, re.M)[1])
            for slug, key in keys.items():
                photo = photos[key]
                images[slug] = photo['src']
                credit = {k: html.escape(photo[k], quote=True) for k in ('title','source','author','licenseUrl','license')}
                credits.append('<li><a href="{source}" rel="noreferrer">{title}</a> · {author} · '
                               '<a href="{licenseUrl}" rel="noreferrer">{license}</a></li>'.format(**credit))
        for theme in entry.get('themes', []):
            src = images[theme['id']]
            if not src.startswith(('data:image/svg+xml;base64,','data:image/webp;base64,')):
                raise ValueError("Illustration de thème non autonome")
            artwork[entry['path'],theme['id']] = f'<img alt="" src="{html.escape(src, quote=True)}">'
    notice = ('<details class="credits"><summary>Crédits des photographies</summary><ul>'
              + ''.join(credits) + '</ul></details>') if credits else ''
    return artwork, notice, ('<style>' + font + '</style>' + license_text if font else '')


def build():
    # L’accueil historique porte uniquement le numéro majeur avant le premier import.
    stamp = ROOT / 'VERSION'
    version = stamp.read_text().strip() if stamp.is_file() else '2'
    if stamp.is_file() and not re.fullmatch(r'[0-9]+\.[0-9]+\.[0-9]+', version):
        raise ValueError('Version invalide')
    manifest = json.loads((ROOT / 'publications.json').read_text(encoding='utf-8'))
    groups = defaultdict(lambda: defaultdict(list))
    paths = set()
    for entry in manifest:
        if entry.get('review') != 'approved' or not entry.get('provenance'):
            raise ValueError('Publication non approuvée')
        rel = PurePosixPath(entry['path'])
        kind = entry.get('distribution', 'catalogue')
        if kind not in ('catalogue', 'pilot'):
            raise ValueError(f'Distribution inconnue : {kind}')
        folder = 'essais' if kind == 'pilot' else 'fiches'
        if rel.is_absolute() or '..' in rel.parts or not rel.parts or rel.parts[0] != folder or rel.suffix != '.html':
            raise ValueError(f'Chemin invalide: {rel}')
        file = DOCS / rel
        if not file.resolve().is_relative_to((DOCS/folder).resolve()) or not file.is_file() or rel.as_posix() in paths:
            raise ValueError(f'Fichier invalide ou dupliqué: {rel}')
        if hashlib.sha256(file.read_bytes()).hexdigest() != entry['sha256']:
            raise ValueError(f'Export modifié sans révision du manifeste: {rel}')
        if stamp.is_file():
            marker = f'data-version="{version}">Version {version}</footer>'
            if file.read_text(encoding='utf-8').count(marker) != 1:
                raise ValueError(f'Version incohérente dans {rel}')
        paths.add(rel.as_posix())
        if kind == 'pilot':
            continue
        theme_ids = set()
        for theme in entry.get('themes', []):
            if (not isinstance(theme, dict) or not re.fullmatch(r'[a-z0-9-]+', theme.get('id', '')) 
                or not isinstance(theme.get('title'), str) or not theme['title'].strip() or theme['id'] in theme_ids):
                raise ValueError(f'Thème invalide : {theme}')
            theme_ids.add(theme['id'])
        groups[entry['level']][entry['subject']].append(entry)
    actual = {p.relative_to(DOCS).as_posix() for p in (DOCS/'fiches').rglob('*') if p.is_file()}
    actual.update(p.relative_to(DOCS).as_posix() for p in (DOCS/'essais').rglob('*.html'))
    if paths != actual:
        raise ValueError(f'Exports hors manifeste: {actual - paths}; manquants: {paths - actual}')
    artwork, credits, font = collection_media([e for e in manifest if e.get('distribution') != 'pilot'])
    esc = html.escape
    sections=[]
    anchors=[]
    for level in sorted(groups, key=lambda x:(LEVELS.index(x) if x in LEVELS else 99,x)):
        rows=[]
        for subject, entries in sorted(groups[level].items()):
            for e in entries:
                href = esc(e["path"], quote=True)
                themes = e.get("themes", [])
                links = "".join(
                    f'<li><a href="{href}?theme={quote(t["id"])}">'
                    f'{artwork.get((e["path"],t["id"]), "")}<span>{esc(t["title"])}</span></a></li>'
                    for t in themes)
                theme_nav = ''
                if links:
                    theme_nav = (f'<details><summary>Choisir un thème ({len(themes)})'
                                 f'<span class="sr"> pour {esc(e["title"])}</span></summary><ul>{links}</ul></details>')
                key = esc(e.get('resumeKey',''), quote=True)
                preview = esc(e.get('preview',''), quote=True)
                rows.append(f"""<li class="entry {preview}">
<a class="activity" href="{href}" data-resume="{key}">
<span class="sample" aria-hidden="true">{illustration(e)}</span>
<span class="detail"><span class="subject">{esc(subject)}</span>
<strong>{esc(e['title'])}</strong><span class="intro">{esc(e.get('invitation',e['description']))}</span></span>
</a>{theme_nav}</li>""")
        slug = re.sub(r'[^a-z0-9-]', '-', level.lower())
        anchors.append(f'<a href="#classe-{slug}">{esc(level)}</a>')
        sections.append(f'<section class="level" id="classe-{slug}"><h2>{esc(level)}</h2><ul class="sheets">{"".join(rows)}</ul></section>')
    template = (ROOT / 'scripts/accueil.html').read_text(encoding='utf-8')
    template = template.replace('{{VERSION}}', version)
    template = template.replace('<!--SITE_NAV-->', (ROOT / 'scripts/navigation.html').read_text(encoding='utf-8'))
    template = template.replace('<!--FONT-->', font).replace('<!--CREDITS-->', credits)
    navigation = '<nav aria-label="Classes">'+''.join(anchors)+'</nav>' if len(anchors)>1 else ''
    return template.replace('<!--CLASSES-->',navigation).replace('<!--CATALOGUE-->', ''.join(sections) or '<p>Aucune fiche disponible pour le moment.</p>')

if __name__ == '__main__':
    parser=argparse.ArgumentParser()
    parser.add_argument('--check',action='store_true')
    args=parser.parse_args()
    rendered=build()
    output=DOCS/'index.html'
    if args.check:
        if not output.is_file() or output.read_text(encoding='utf-8') != rendered:
            raise SystemExit('Catalogue obsolète : exécuter python3 scripts/catalogue.py')
        print('Catalogue et exports approuvés : OK')
    else:
        output.write_text(rendered,encoding='utf-8')
