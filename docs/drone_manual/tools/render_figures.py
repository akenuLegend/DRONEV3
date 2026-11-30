"""Print and render a local gallery to inspect diagrams before book assembly."""
from pathlib import Path
import html
import json
import subprocess
import sys
import time

import build_book

BASE = build_book.BASE
sys.path.insert(0, str(build_book.WORKSPACE / '.manual_tooling'))
import pymupdf

files = sorted((BASE / 'figures').glob('*.svg'))
if not files:
    raise SystemExit('No SVG figures yet.')
content = '<!doctype html><html lang="vi"><head><meta charset="utf-8"><style>' + \
    '@page{size:A4;margin:15mm}body{font-family:Segoe UI,Arial;margin:0}' + \
    'figure{margin:0;break-after:page}img{width:100%;max-height:245mm;object-fit:contain}' + \
    'figcaption{font-size:11pt;color:#123d59;margin:8mm 0}</style></head><body>'
for path in files:
    content += f'<figure><figcaption>{html.escape(path.name)}</figcaption><img src="{path.as_uri()}"></figure>'
content += '</body></html>'
gallery = BASE / 'build/figure_gallery.html'
gallery.parent.mkdir(exist_ok=True)
gallery.write_text(content, encoding='utf-8')
pdf_path = BASE / 'build/figure_gallery.pdf'
if pdf_path.exists():
    pdf_path.unlink()
cmd = [str(build_book.find_browser()), '--headless', '--no-sandbox', '--disable-gpu',
       '--no-first-run', '--no-default-browser-check', '--allow-file-access-from-files',
       '--no-pdf-header-footer', '--user-data-dir=' + str(build_book.WORKSPACE / '.manual_tooling/browser-gallery'),
       '--print-to-pdf=' + str(pdf_path), gallery.as_uri()]
result = subprocess.run(cmd, capture_output=True, timeout=120)
deadline = time.monotonic() + 10
while not pdf_path.exists() and time.monotonic() < deadline:
    time.sleep(.2)
if not pdf_path.exists():
    raise RuntimeError(result.stderr.decode('utf-8', errors='replace')[-2000:])
output = BASE / 'build/figures_rendered'
output.mkdir(exist_ok=True)
from PIL import Image, ImageDraw
pdf = pymupdf.open(pdf_path)
tiles = []
for i, page in enumerate(pdf):
    path = output / f'figure_{i+1:02d}.png'
    page.get_pixmap(matrix=pymupdf.Matrix(1.4, 1.4), alpha=False).save(path)
    thumb = Image.open(path).convert('RGB')
    thumb.thumbnail((250, 360))
    tiles.append(thumb)
for offset in range(0, len(tiles), 12):
    sheet = Image.new('RGB', (4*270, 3*395), '#dce5eb')
    draw = ImageDraw.Draw(sheet)
    for j, tile in enumerate(tiles[offset:offset+12]):
        x, y = (j % 4)*270+10, (j // 4)*395+24
        sheet.paste(tile, (x, y))
        draw.text((x, y-18), f'Figure page {offset+j+1}', fill='#162b3a')
    sheet.save(output / f'contact_{offset//12+1:02d}.png')
print(json.dumps({'svg_figures': len(files), 'gallery_pages': len(pdf), 'render_directory': str(output)}))
