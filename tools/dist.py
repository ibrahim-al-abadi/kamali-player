#!/usr/bin/env python3
"""python3 tools/dist.py [OUT]  - the site as Netlify should serve it (default dist), plus OUT.zip for a drag-and-drop upload."""
import hashlib, os, shutil, sys
S = os.path.abspath(os.path.join(os.path.dirname(os.path.abspath(__file__)), '..')); O = os.path.abspath(sys.argv[1] if len(sys.argv) > 1 else S + '/dist')
shutil.rmtree(O, ignore_errors=True); os.makedirs(O); h = hashlib.sha256()
for f in ['index.html', 'style.css', 'data.js', 'art.js', 'app.js', 'manifest.webmanifest', 'sw.js']:
    shutil.copy(f'{S}/{f}', O); h.update(open(f'{S}/{f}', 'rb').read())
for d in ('fonts', 'icons', 'covers', 'splash'):
    shutil.copytree(f'{S}/{d}', f'{O}/{d}'); [h.update(open(f'{S}/{d}/{f}', 'rb').read()) for f in sorted(os.listdir(f'{S}/{d}'))]
s = open(f'{O}/sw.js').read(); assert 'kamali-dev' in s; open(f'{O}/sw.js', 'w').write(s.replace('kamali-dev', 'kamali-' + h.hexdigest()[:10]))
open(f'{O}/robots.txt', 'w').write('User-agent: *\nDisallow: /\n')
open(f'{O}/_headers', 'w').write('/*\n  X-Robots-Tag: noindex\n  X-Content-Type-Options: nosniff\n  Cache-Control: public, max-age=0, must-revalidate\n/*.woff2\n  Cache-Control: public, max-age=31536000, immutable\n')
shutil.make_archive(O, 'zip', O); print(O + '.zip', os.path.getsize(O + '.zip') // 1024, 'KB')
