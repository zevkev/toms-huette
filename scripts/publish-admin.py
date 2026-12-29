"""Veröffentlicht die Verwaltung als eigene Website (admin.tomshuetteborkum.de).

Aufruf: python scripts/publish-admin.py
Quelle ist dieses Repository, Ziel ist zevkev/toms-huette-admin. Firebase-Konfiguration und
Ferien kommen zur Laufzeit von der Hauptseite, damit nichts doppelt gepflegt wird.
"""
import re
import shutil
import subprocess
import tempfile
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
SITE = 'https://tomshuetteborkum.de/'
REPO = 'https://github.com/zevkev/toms-huette-admin.git'
MODULES = ['admin', 'store', 'pricing', 'calendar', 'holidays', 'config-defaults']


def git(*args, cwd):
    return subprocess.run(['git', *args], cwd=cwd, check=True, capture_output=True, text=True, encoding='utf-8').stdout.strip()


version = git('rev-parse', '--short=8', 'HEAD', cwd=ROOT)
out = Path(tempfile.mkdtemp(prefix='toms-admin-')) / 'site'
git('clone', '-q', REPO, str(out), cwd=ROOT)
for folder in ('css', 'js', 'images'):
    (out / folder).mkdir(exist_ok=True)

html = (ROOT / 'admin/index.html').read_text(encoding='utf-8')
html = html.replace('href="../"', f'href="{SITE}"').replace('data-base="../"', 'data-base=""').replace('"../', '"')
html = html.replace('content="dev"', f'content="{version}"')
html = re.sub(r'((?:src|href)="(?:js|css)/[a-z-]+\.(?:js|css))"', rf'\1?v={version}"', html)
(out / 'index.html').write_text(html, encoding='utf-8', newline='\n')

for name in MODULES:
    js = (ROOT / f'js/{name}.js').read_text(encoding='utf-8')
    js = re.sub(r"(from '\./[a-z-]+\.js)'", rf"\1?v={version}'", js)
    (out / f'js/{name}.js').write_text(js, encoding='utf-8', newline='\n')
(out / 'js/firebase-config.js').write_text(f"export {{ firebaseConfig }} from '{SITE}js/firebase-config.js';\n", encoding='utf-8', newline='\n')
(out / 'js/ferien-data.js').write_text(f"export {{ FERIEN_DATA }} from '{SITE}js/ferien-data.js';\n", encoding='utf-8', newline='\n')

for name in ('style', 'admin'):
    shutil.copy(ROOT / f'css/{name}.css', out / f'css/{name}.css')
for name in ('favicon.svg', 'apple-touch-icon.png'):
    shutil.copy(ROOT / f'images/{name}', out / f'images/{name}')
(out / 'CNAME').write_text('admin.tomshuetteborkum.de\n', encoding='utf-8', newline='\n')
(out / 'version.json').write_text(f'{{"build": "{version}"}}\n', encoding='utf-8', newline='\n')
(out / '404.html').unlink(missing_ok=True)

git('add', '-A', cwd=out)
if git('status', '--porcelain', cwd=out):
    git('-c', 'user.name=Toms Hütte', '-c', 'user.email=tomshuette.borkum@gmx.de', 'commit', '-q', '-m',
        f'Verwaltung {version}\n\nCo-Authored-By: Claude Opus 5.6 <noreply@anthropic.com>', cwd=out)
    git('push', '-q', 'origin', 'main', cwd=out)
    print(f'Verwaltung {version} veröffentlicht ({out})')
else:
    print('Keine Änderungen')
