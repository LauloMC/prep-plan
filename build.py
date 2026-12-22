#!/usr/bin/env python3
"""Assemble index.html from template.html + v2.css + fonts + program.json, and stamp sw.js.
Usage: python3 build.py   (then commit & push; the GitHub Action also runs it on every push)"""
import re, pathlib, base64, hashlib, json
root = pathlib.Path(__file__).parent
prog_txt = (root/'program.json').read_text(encoding='utf-8')
prog = json.loads(prog_txt)
css = (root/'v2.css').read_text(encoding='utf-8')
fonts = root/'fonts'
def b64(p): return base64.b64encode(p.read_bytes()).decode()
css = css.replace('__POIRET__', b64(fonts/'poiret-one-latin-400-normal.woff2')).replace('__JOSEFIN__', b64(fonts/'josefin-sans-latin-600-normal.woff2'))
html = (root/'template.html').read_text(encoding='utf-8')
html = html.replace('__V2_CSS__', css).replace('__PROGRAM_JSON__', prog_txt.replace('</', '<\\/'))
(root/'index.html').write_text(html, encoding='utf-8')
build = hashlib.sha1(html.encode()).hexdigest()[:10]
sw = (root/'sw.src.js').read_text(encoding='utf-8').replace('__BUILD__', build)
(root/'sw.js').write_text(sw, encoding='utf-8')
print('index.html built, program', prog['version'], 'build', build)
