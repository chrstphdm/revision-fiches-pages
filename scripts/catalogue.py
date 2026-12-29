#!/usr/bin/env python3
"""Construit uniquement le catalogue des exports vérifiés et inscrit au manifeste."""
import argparse
import hashlib
import html
import json
from pathlib import Path, PurePosixPath
from collections import defaultdict

ROOT = Path(__file__).resolve().parents[1]
DOCS = ROOT / 'docs'
LEVELS = ['CP','CE1','CE2','CM1','CM2','6e','5e','4e','3e','2de','1re','Terminale']

def build():
    manifest = json.loads((ROOT / 'publications.json').read_text(encoding='utf-8'))
    groups = defaultdict(lambda: defaultdict(list))
    paths = set()
    for entry in manifest:
        if entry.get('review') != 'approved' or not entry.get('provenance'):
            raise ValueError('Publication non approuvée')
        rel = PurePosixPath(entry['path'])
        if rel.is_absolute() or '..' in rel.parts or rel.parts[0] != 'fiches' or rel.suffix != '.html':
            raise ValueError(f'Chemin invalide: {rel}')
        file = DOCS / rel
        if not file.resolve().is_relative_to((DOCS/'fiches').resolve()) or not file.is_file() or rel.as_posix() in paths:
            raise ValueError(f'Fichier invalide ou dupliqué: {rel}')
        if hashlib.sha256(file.read_bytes()).hexdigest() != entry['sha256']:
            raise ValueError(f'Export modifié sans révision du manifeste: {rel}')
        paths.add(rel.as_posix())
        groups[entry['level']][entry['subject']].append(entry)
    actual = {p.relative_to(DOCS).as_posix() for p in (DOCS/'fiches').rglob('*') if p.is_file()}
    if paths != actual:
        raise ValueError(f'Exports hors manifeste: {actual - paths}; manquants: {paths - actual}')
    esc = html.escape
    sections=[]
    for level in sorted(groups, key=lambda x:(LEVELS.index(x) if x in LEVELS else 99,x)):
        subjects=[]
        for subject, entries in sorted(groups[level].items()):
            rows=[]
            for e in entries:
                rows.append(f'<li><a class="activity" href="{esc(e["path"],quote=True)}"><span class="sample" aria-hidden="true">{esc(e["mark"])}</span><span class="detail"><strong>{esc(e["title"])}</strong><span>{esc(e["description"])}</span></span><span class="arrow" aria-hidden="true">→</span></a></li>')
            subjects.append(f'<section class="subject"><h3>{esc(subject)}</h3><ul>{"".join(rows)}</ul></section>')
        sections.append(f'<section class="level"><h2>{esc(level)}</h2>{"".join(subjects)}</section>')
    return TEMPLATE.replace('<!--CATALOGUE-->', ''.join(sections) or '<p>Aucune fiche disponible pour le moment.</p>')

TEMPLATE = """<!doctype html>
<html lang="fr"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width, initial-scale=1, viewport-fit=cover">
<meta name="description" content="Fiches de révision interactives par classe et matière."><title>Mes fiches de révision</title>
<style>
:root{color-scheme:light;--bg:#edf3f4;--ink:#193947;--brand:#17546a;--muted:#46636c;--line:#c1d1d6;--surface:#fff;--focus:#a66012}
*{box-sizing:border-box}body{margin:0;background:var(--bg);color:var(--ink);font:18px/1.5 system-ui,-apple-system,BlinkMacSystemFont,"Segoe UI",sans-serif;-webkit-text-size-adjust:100%}main{max-width:920px;margin:auto;padding:clamp(20px,5vw,56px) clamp(16px,4vw,36px) 48px}header{padding-bottom:25px;border-bottom:1px solid var(--line);margin-bottom:30px}
h1{font-size:clamp(32px,5vw,48px);line-height:1.12;letter-spacing:-.03em;margin:0 0 12px;text-wrap:balance}header p{max-width:55ch;margin:0;color:var(--muted)}
h2{font-size:28px;line-height:1.2;letter-spacing:-.02em;margin:0 0 14px}h3{font-size:18px;color:var(--muted);margin:0 0 10px}.level+.level{margin-top:32px}.subject+.subject{margin-top:22px}
ul{list-style:none;padding:0;margin:0;display:grid;gap:12px}.activity{display:grid;grid-template-columns:104px minmax(0,1fr) 24px;align-items:center;gap:18px;min-height:100px;border:1px solid var(--line);border-radius:16px;background:var(--surface);padding:16px;color:inherit;text-decoration:none}
.sample{display:grid;place-items:center;min-height:66px;background:#e7f2f4;border-radius:10px;font-size:22px;font-weight:700;color:var(--brand);font-variant-numeric:tabular-nums;letter-spacing:-.03em;white-space:nowrap}.detail{display:grid;gap:3px;min-width:0}.detail strong{font-size:21px;line-height:1.25;color:var(--brand)}.detail span{font-size:16px;color:var(--muted)}.arrow{font-size:24px;color:var(--brand);text-align:right}
a:focus-visible{outline:3px solid var(--focus);outline-offset:3px}::selection{background:#c9e5e8;color:var(--ink)}@media(hover:hover){.activity:hover{border-color:var(--brand);background:#f9fcfc}}.activity:active{background:#e7f2f4}
footer{margin-top:36px;border-top:1px solid var(--line);padding-top:18px;font-size:14px;color:var(--muted)}
@media(max-width:480px){main{padding:24px 14px 36px}.activity{grid-template-columns:72px minmax(0,1fr) 18px;gap:10px;padding:12px}.sample{font-size:16px;min-height:60px}.detail strong{font-size:18px}.detail span{font-size:15px}.arrow{font-size:20px}}
</style></head>
<body><main><header><h1>Mes fiches de révision</h1><p>Choisis un exercice pour apprendre, t’entraîner ou t’évaluer à ton rythme.</p></header>
<!--CATALOGUE-->
<footer>Versions de test · Sans compte ni collecte de résultats.</footer></main></body></html>
"""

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
