"""Build a static site for the solutions, with a copy button on every code box.

Usage:  python site/build.py            -> writes the site to _site/
Open _site/index.html in a browser, or deploy _site/ to GitHub Pages.
"""

import html
import json
import re
import shutil
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
SOLUTIONS = ROOT / 'solutions'
OUT = ROOT / '_site'
ASSETS = Path(__file__).resolve().parent / 'assets'

# extension -> (tab label, highlight.js language, sort order)
LANGS = {
    'cpp': ('C++', 'cpp', 0),
    'java': ('Java', 'java', 1),
    'py': ('Python', 'python', 2),
    'ts': ('TypeScript', 'typescript', 3),
    'sql': ('MySQL', 'sql', 4),
    'sh': ('Bash', 'bash', 5),
}

HLJS = 'https://cdn.jsdelivr.net/gh/highlightjs/cdn-release@11.9.0/build'


def slugify(name: str) -> str:
  return re.sub(r'[^a-z0-9]+', '-', name.lower()).strip('-')


def page(title: str, body: str, prefix: str) -> str:
  return f'''<!doctype html>
<html lang="en">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>{html.escape(title)}</title>
<link rel="stylesheet" href="{HLJS}/styles/github.min.css" media="(prefers-color-scheme: light)">
<link rel="stylesheet" href="{HLJS}/styles/github-dark.min.css" media="(prefers-color-scheme: dark)">
<link rel="stylesheet" href="{prefix}assets/style.css">
</head>
<body>
<header><a href="{prefix}index.html" class="brand">LeetCode Solutions</a></header>
<main>
{body}
</main>
<script src="{HLJS}/highlight.min.js"></script>
<script src="{prefix}assets/app.js"></script>
</body>
</html>
'''


def variant_key(path: Path) -> tuple:
  # "1000.cpp" -> 1, "1000-2.cpp" -> 2
  m = re.search(r'-(\d+)$', path.stem)
  return (int(m.group(1)) if m else 1,)


def build_problem(folder: Path) -> dict | None:
  files = [f for f in folder.iterdir() if f.is_file() and f.suffix[1:] in LANGS]
  if not files:
    return None
  files.sort(key=lambda f: (LANGS[f.suffix[1:]][2], variant_key(f)))

  m = re.match(r'(\d+)\.\s*(.*)', folder.name)
  number, name = (int(m.group(1)), m.group(2).strip()) if m else (0, folder.name)
  slug = slugify(folder.name)

  # Count how many approaches each language has, to label "C++ (2)" etc.
  per_lang: dict[str, int] = {}
  for f in files:
    per_lang[f.suffix[1:]] = per_lang.get(f.suffix[1:], 0) + 1

  tabs, panels = [], []
  for i, f in enumerate(files):
    ext = f.suffix[1:]
    label, hl, _ = LANGS[ext]
    if per_lang[ext] > 1:
      label += f' ({variant_key(f)[0]})'
    code = f.read_text(encoding='utf-8', errors='replace').rstrip('\n')
    active = ' active' if i == 0 else ''
    tabs.append(
        f'<button class="tab{active}" data-tab="{i}">{html.escape(label)}</button>')
    panels.append(
        f'<div class="panel{active}" data-panel="{i}">'
        f'<div class="code-box">'
        f'<button class="copy-btn" type="button" aria-label="Copy code">Copy</button>'
        f'<pre><code class="language-{hl}">{html.escape(code)}</code></pre>'
        f'</div></div>')

  body = (
      f'<h1>{number}. {html.escape(name)}</h1>'
      f'<p class="links"><a href="https://leetcode.com/problems/{slugify(name)}/" '
      f'target="_blank" rel="noopener">Open on LeetCode ↗</a></p>'
      f'<div class="tabs">{"".join(tabs)}</div>'
      f'{"".join(panels)}')
  (OUT / 'problems' / f'{slug}.html').write_text(
      page(f'{number}. {name}', body, '../'), encoding='utf-8')

  return {'n': number, 't': name, 's': slug,
          'l': sorted({LANGS[f.suffix[1:]][0] for f in files},
                      key=lambda x: [v[0] for v in LANGS.values()].index(x))}


def main() -> None:
  if OUT.exists():
    shutil.rmtree(OUT)
  (OUT / 'problems').mkdir(parents=True)
  shutil.copytree(ASSETS, OUT / 'assets')

  index = []
  for folder in SOLUTIONS.iterdir():
    if folder.is_dir():
      entry = build_problem(folder)
      if entry:
        index.append(entry)
  index.sort(key=lambda e: e['n'])

  body = (
      '<h1>LeetCode Solutions</h1>'
      f'<input id="search" type="search" placeholder="Search {len(index)} problems by number or name…" autofocus>'
      '<ul id="list"></ul>'
      f'<script>window.PROBLEMS = {json.dumps(index, separators=(",", ":"))};</script>')
  (OUT / 'index.html').write_text(page('LeetCode Solutions', body, ''),
                                  encoding='utf-8')
  (OUT / '.nojekyll').write_text('')
  print(f'Built {len(index)} problems into {OUT}')


if __name__ == '__main__':
  main()
