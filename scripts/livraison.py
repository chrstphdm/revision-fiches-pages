"""Importer une livraison approuvée ou vérifier et empaqueter le site public."""
import argparse
import hashlib
import json
from pathlib import Path
import re
import shutil
import zipfile
import time
from urllib.request import urlopen

from catalogue import ROOT, DOCS, build

VERSION = ROOT / 'VERSION'
MANIFEST = ROOT / 'publications.json'


def number(text):
    if not re.fullmatch(r'(?:0|[1-9][0-9]*)\.(?:0|[1-9][0-9]*)\.(?:0|[1-9][0-9]*)', text):
        raise ValueError(f'Numéro de version invalide {text!r}')
    return tuple(map(int, text.split('.')))


def manifest():
    entries = json.loads(MANIFEST.read_text(encoding='utf-8'))
    for entry in entries:
        path = Path(entry['path'])
        if (entry['review'] != 'approved' or path.is_absolute() or '..' in path.parts
                or path.parts[0] not in ('fiches', 'essais') or path.suffix != '.html'):
            raise ValueError(f'Entrée non approuvée {path}')
    return entries


def stage(bundle):
    version = (bundle/'VERSION').read_text().strip()
    current = VERSION.read_text().strip() if VERSION.exists() else '2.0.0'
    if number(version) <= number(current):
        raise ValueError(f'La version {version} ne suit pas {current}')
    entries = manifest()
    paths = {e['path'] for e in entries}
    expected = paths | {'navigation.html', 'VERSION'}
    actual = {p.relative_to(bundle).as_posix() for p in bundle.rglob('*') if p.is_file()}
    if expected != actual:
        raise ValueError(f'Contenu hors manifeste ou manquant {expected ^ actual}')
    for entry in entries:
        source = bundle / entry['path']
        if f'data-version="{version}"' not in source.read_text(encoding='utf-8'):
            raise ValueError(f'Version incohérente dans {source}')
        entry['sha256'] = hashlib.sha256(source.read_bytes()).hexdigest()
    for path in paths:
        shutil.copyfile(bundle/path, DOCS/path)
    shutil.copyfile(bundle/'navigation.html', ROOT/'scripts/navigation.html')
    VERSION.write_text(version+'\n')
    MANIFEST.write_text(json.dumps(entries, indent=2, ensure_ascii=False)+'\n', encoding='utf-8')
    (DOCS/'index.html').write_text(build(), encoding='utf-8')


def archive(destination):
    version = VERSION.read_text().strip()
    number(version)
    if (DOCS/'index.html').read_text(encoding='utf-8') != build():
        raise ValueError('Accueil obsolète')
    files = ['index.html'] + [e['path'] for e in manifest()]
    with zipfile.ZipFile(destination, 'w', compression=zipfile.ZIP_DEFLATED) as z:
        for path in files:
            z.write(DOCS/path, path)
        z.writestr('LIRE-MOI.txt', f'Mes fiches de révision {version}\n'
                   'Décompressez le dossier complet puis ouvrez index.html.\n'
                   'Le pilote Collection est accessible séparément dans essais.\n'
                   'La reprise hors ligne dépend du navigateur. Les crédits figurent dans les fiches.\n')


def verify():
    site = 'https://chrstphdm.github.io/revision-fiches-pages/'
    pending = {'index.html'} | {e['path'] for e in manifest()}
    for attempt in range(24):
        for path in sorted(pending):
            try:
                with urlopen(f'{site}{path}?check={time.time_ns()}', timeout=12) as res:
                    if res.read() == (DOCS/path).read_bytes():
                        pending.remove(path)
            except OSError as exc:
                print(path, exc)
        if not pending:
            return
        print('En attente de GitHub Pages', pending, flush=True)
        time.sleep(10)
    raise RuntimeError(f'Pages non synchronisées {pending}')


if __name__ == '__main__':
    parser = argparse.ArgumentParser()
    group = parser.add_mutually_exclusive_group(required=True)
    group.add_argument('--importer', type=Path)
    group.add_argument('--archive', type=Path)
    group.add_argument('--verifier', action='store_true')
    args = parser.parse_args()
    if args.importer:
        stage(args.importer)
    elif args.archive:
        archive(args.archive)
    else:
        verify()
