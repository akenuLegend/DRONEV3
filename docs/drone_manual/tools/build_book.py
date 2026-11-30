"""Assemble the Vietnamese manual, make standalone HTML and optionally print PDF.

python docs/drone_manual/tools/build_book.py --pdf --check --render
Dependencies are installed in .manual_tooling/ or a normal Python environment.
This script never uploads or flashes firmware.
"""
from __future__ import annotations

import argparse
import hashlib
import html
import json
import os
from pathlib import Path
import re
import shutil
import subprocess
import sys
import time
import unicodedata
import xml.etree.ElementTree as ET

BASE = Path(__file__).resolve().parents[1]
WORKSPACE = BASE.parents[1]
sys.path.insert(0, str(WORKSPACE / '.manual_tooling'))

CSS = r'''
@page { size: A4; margin: 17mm 16mm 18mm; }
* { box-sizing: border-box; }
html { font-family: "Segoe UI", Arial, sans-serif; color: #162b3a; }
body { max-width: 900px; margin: 0 auto; padding: 24px; font-size: 15px; line-height: 1.6; }
h1,h2,h3,h4 { line-height: 1.3; color: #123d59; break-after: avoid; }
h1 { font-size: 28px; margin-top: 36px; border-bottom: 2px solid #168585; padding-bottom: 10px; }
h2 { font-size: 22px; margin-top: 28px; }
h3 { font-size: 18px; }
p { margin: .7em 0; }
a { color: #08677c; overflow-wrap: anywhere; }
img { display: block; max-width: 100%; max-height: 680px; height: auto; margin: 20px auto 8px; }
img + em, p:has(img) + p { color: #456071; }
figure { margin: 18px 0; break-inside: avoid; }
blockquote { border-left: 4px solid #168585; padding: 8px 16px; margin: 16px 0; background: #edf6f6; }
table { width: 100%; border-collapse: collapse; font-size: 13px; margin: 16px 0; }
th,td { border: 1px solid #ccd6de; padding: 7px 8px; text-align: left; vertical-align: top; overflow-wrap: anywhere; }
th { background: #e8f1f5; }
tr { break-inside: avoid; }
code { font-family: Consolas, "Courier New", monospace; font-size: .88em; overflow-wrap: anywhere; }
pre { background: #f0f4f7; border: 1px solid #dce5eb; padding: 11px; white-space: pre-wrap; overflow-wrap: anywhere; font-size: 12px; line-height: 1.45; }
pre code { font-size: inherit; }
li { margin: 4px 0; }
.cover { text-align: center; padding: 45px 0; }
.cover h1 { border: none; font-size: 38px; }
.toc { font-size: 15px; }
.toc a { text-decoration: none; }
.toc ul { list-style: none; padding-left: 0; }
.toc ul ul { padding-left: 20px; }
.print-hint { background: #edf6f6; padding: 12px; }
@media print {
 body { margin: 0; padding: 0; max-width: none; font-size: 10.5pt; line-height: 1.47; }
 h1 { font-size: 22pt; break-before: page; margin-top: 0; }
 h2 { font-size: 16pt; } h3 { font-size: 12.5pt; }
 .cover { break-after: page; padding-top: 38mm; }
 .cover h1 { break-before: auto; font-size: 28pt; }
 table { font-size: 8.2pt; }
 th,td { padding: 4px 5px; }
 pre { font-size: 8pt; line-height: 1.4; }
 img { max-height: 185mm; max-width: 100%; break-inside: avoid; }
 p:has(img) { break-inside: avoid; break-after: avoid; }
 .print-hint { display: none; }
 .toc { font-size: 10.5pt; line-height: 1.25; }
 .toc li { margin: 2px 0; }
 .toc ul ul { display: none; }
 .workbench-schema th:first-child, .workbench-schema td:first-child { white-space: nowrap; }
 a { color: #123d59; text-decoration: none; }
 p { orphans: 3; widows: 3; }
 .measurement-forms { break-before: page; }
 .measurement-forms td { padding: 10px 6px; }
 .measurement-forms th:last-child { min-width: 16mm; white-space: nowrap; }
 .measurement-forms h2 { margin-top: 0; }
}
'''


def chapter_files() -> list[Path]:
    files = sorted((BASE / 'chapters').glob('[0-9][0-9]_*.md'))
    numbers = [int(p.name[:2]) for p in files]
    if numbers != list(range(1, 14)):
        raise ValueError(f'Expected exactly chapters 01–13, found {numbers}')
    return files


def normalize_links(text: str, chapter: Path) -> str:
    # Resolve every local chapter link relative to the assembled book, including
    # firmware-source links that reach outside docs/drone_manual/.
    def replace(match: re.Match) -> str:
        target = match.group(1)
        if re.match(r'^[a-zA-Z][a-zA-Z0-9+.-]*:', target) or target.startswith('#'):
            return match.group(0)
        path_part, separator, fragment = target.partition('#')
        if not path_part:
            return match.group(0)
        absolute = (chapter.parent / path_part).resolve()
        if absolute.parent == (BASE / 'chapters').resolve() and absolute.suffix == '.md' and absolute.exists():
            if fragment:
                return '](#' + fragment + ')'
            from markdown.extensions.toc import slugify
            title = re.search(r'^#\s+(.+)$', absolute.read_text(encoding='utf-8'), re.M)
            if title:
                return '](#' + slugify(title.group(1), '-') + ')'
        relative = os.path.relpath(absolute, BASE).replace('\\', '/')
        return '](' + relative + (separator + fragment if separator else '') + ')'
    return re.sub(r'\]\(([^)]+)\)', replace, text)


def make_markdown(files: list[Path]) -> str:
    front_path = BASE / 'front_matter.md'
    front = front_path.read_text(encoding='utf-8')
    chapters = '\n\n'.join(normalize_links(p.read_text(encoding='utf-8'), p) for p in files)
    appendix_path = BASE / 'appendices.md'
    appendix = appendix_path.read_text(encoding='utf-8') if appendix_path.exists() else ''
    forms_path = BASE / 'examples' / 'measurement_forms.md'
    if forms_path.exists():
        forms = normalize_links(forms_path.read_text(encoding='utf-8'), forms_path)
        for i, letter in enumerate('ABCDE', 1):
            forms = re.sub(r'^## ' + letter + r'\.\s+',
                           f'### D.{i}. Phiếu {letter} — ', forms, flags=re.M)
        forms = re.sub(r'^# .+$', '## D. Phiếu đo và nghiệm thu để in, điền', forms, count=1, flags=re.M)
        appendix += '\n\n<div class="measurement-forms" markdown="1">\n\n' + forms + '\n\n</div>\n'
    return front.rstrip() + '\n\n' + chapters.rstrip() + '\n\n' + appendix.rstrip() + '\n'


def make_html(source: str) -> str:
    import markdown
    body = markdown.markdown(source, extensions=['tables', 'fenced_code', 'toc', 'attr_list', 'sane_lists', 'md_in_html'],
                             extension_configs={'toc': {'toc_depth': '1-2', 'title': ''}}, output_format='html')
    # Keep short CLI mode names intact in the schema table without widening
    # unrelated tables or changing the chapter source reviewed by the authors.
    body = body.replace('<table>\n<thead>\n<tr>\n<th>Kind</th>',
                        '<table class="workbench-schema">\n<thead>\n<tr>\n<th>Kind</th>')
    return '<!doctype html>\n<html lang="vi"><head><meta charset="utf-8">' + \
        '<meta name="viewport" content="width=device-width,initial-scale=1">' + \
        '<title>Học và xây dựng drone giữ độ cao, vị trí ngang</title><style>' + CSS + \
        '</style></head><body>' + body + '</body></html>'


def check_links(files: list[Path], source: str) -> list[str]:
    problems: list[str] = []
    for path, content in [(BASE / 'DRONE_BUILD_MANUAL.md', source)] + \
            [(p, p.read_text(encoding='utf-8')) for p in files]:
        for match in re.finditer(r'!?\[[^\]]*\]\(([^)]+)\)', content):
            target = match.group(1).strip().split(' "', 1)[0].strip('<>')
            if re.match(r'^[a-zA-Z][a-zA-Z0-9+.-]*:', target) or target.startswith('#'):
                continue
            target = target.split('#', 1)[0]
            if target and not (path.parent / target).exists():
                problems.append(f'{path.relative_to(BASE)}: missing {target}')
    for marker in ['chèn hình tại đây', 'TODO', 'TBD', 'placeholder']:
        if marker.lower() in source.lower():
            problems.append(f'Unresolved marker in book: {marker}')
    return problems


def find_browser() -> Path:
    candidates = [os.environ.get('MANUAL_BROWSER', ''),
                  r'C:\Program Files\Google\Chrome\Application\chrome.exe',
                  r'C:\Program Files (x86)\Microsoft\Edge\Application\msedge.exe']
    for candidate in candidates:
        if candidate and Path(candidate).is_file():
            return Path(candidate)
    raise FileNotFoundError('Chrome/Edge not found; set MANUAL_BROWSER to its executable.')


def print_pdf(no_sandbox: bool = False) -> None:
    browser = find_browser()
    target = BASE / 'DRONE_BUILD_MANUAL.pdf'
    pending = BASE / 'build' / 'manual.pending.pdf'
    pending.parent.mkdir(exist_ok=True)
    if pending.exists():
        pending.unlink()
    cmd = [str(browser), '--headless', '--disable-gpu', '--no-first-run', '--no-default-browser-check',
           '--allow-file-access-from-files', '--no-pdf-header-footer',
           '--user-data-dir=' + str(WORKSPACE / '.manual_tooling' / 'browser-profile'),
           '--print-to-pdf=' + str(pending), (BASE / 'DRONE_BUILD_MANUAL.html').as_uri()]
    if no_sandbox:
        cmd.insert(1, '--no-sandbox')
    result = subprocess.run(cmd, capture_output=True, timeout=150)
    deadline = time.monotonic() + 10
    while not pending.exists() and time.monotonic() < deadline:
        time.sleep(.2)
    if result.returncode or not pending.exists() or pending.stat().st_size < 10000:
        raise RuntimeError('PDF export failed: ' + result.stderr.decode('utf-8', errors='replace')[-3000:])
    pending.replace(target)
    # Chromium keeps clickable HTML anchors. Add printed page numbers and PDF
    # chapter bookmarks without repaginating the browser's layout.
    import pymupdf as fitz
    document = fitz.open(target)
    for i, page in enumerate(document):
        if i:
            page.insert_textbox(fitz.Rect(40, page.rect.height - 33,
                                          page.rect.width - 40, page.rect.height - 16),
                                f'{i + 1} / {len(document)}', fontsize=8,
                                fontname='helv', align=1, color=(.27, .37, .44))
    bookmarks = []
    for chapter in chapter_files():
        title = re.search(r'^#\s+(.+)$', chapter.read_text(encoding='utf-8'), re.M).group(1)
        prefix = title.split('.', 1)[0] + '.'
        for i, page in enumerate(document):
            # Heading occupies its own line at each chapter opening. The TOC
            # has the whole title on one line too, so require the larger font.
            spans = [span for block in page.get_text('dict')['blocks'] if 'lines' in block
                     for line in block['lines'] for span in line['spans']]
            if any(span['size'] > 19 and span['text'].startswith(prefix) for span in spans):
                bookmarks.append([1, title, i + 1])
                break
    if bookmarks:
        document.set_toc(bookmarks)
    document.set_metadata({'title': 'Học và xây dựng drone giữ độ cao, vị trí ngang',
                           'author': 'Project drovev3', 'subject': 'Manual theo DESIGN v1.0'})
    numbered = BASE / 'build' / 'manual.numbered.pdf'
    document.save(numbered, garbage=3, deflate=True)
    document.close()
    numbered.replace(target)


def inspect_pdf(render: bool) -> dict:
    import pymupdf as fitz
    pdf = fitz.open(BASE / 'DRONE_BUILD_MANUAL.pdf')
    texts = [p.get_text() for p in pdf]
    pdf_links = [link for page in pdf for link in page.get_links()]
    internal_links = [link for link in pdf_links if link['kind'] in (fitz.LINK_GOTO, fitz.LINK_NAMED)]
    report = {'pages': len(pdf), 'bytes': (BASE / 'DRONE_BUILD_MANUAL.pdf').stat().st_size,
              'chapter_bookmarks': pdf.get_toc(),
              'internal_link_count': len(internal_links),
              'unresolved_internal_destinations': [link.get('nameddest', str(link)) for link in internal_links
                                                   if not 0 <= link.get('page', -1) < len(pdf)],
              'empty_pages': [i + 1 for i, t in enumerate(texts) if not t.strip()],
              'replacement_character_count': sum(t.count('\ufffd') for t in texts),
              'rendered_pages': [], 'text_outside_page': []}
    for i, page in enumerate(pdf):
        for block in page.get_text('blocks'):
            x0, y0, x1, y1 = block[:4]
            if x0 < -1 or y0 < -1 or x1 > page.rect.width + 1 or y1 > page.rect.height + 1:
                report['text_outside_page'].append(i + 1)
                break
    if render:
        output = BASE / 'build' / 'rendered'
        output.mkdir(parents=True, exist_ok=True)
        # A shorter revision must not leave images of removed pages from the
        # previous export. Only replace filenames owned by this renderer.
        for stale in output.iterdir():
            if stale.is_file() and re.fullmatch(r'(page_[0-9]{3}|contact_[0-9]{2})\.png', stale.name):
                stale.unlink()
        # Render every page. The contact sheets make systematic review possible.
        from PIL import Image, ImageDraw
        tiles: list[tuple[int, Image.Image]] = []
        for i, page in enumerate(pdf):
            pix = page.get_pixmap(matrix=fitz.Matrix(1.2, 1.2), alpha=False)
            filename = output / f'page_{i + 1:03d}.png'
            pix.save(filename)
            report['rendered_pages'].append(i + 1)
            thumb = Image.open(filename).convert('RGB')
            thumb.thumbnail((238, 340))
            tiles.append((i + 1, thumb))
        for offset in range(0, len(tiles), 16):
            sheet = Image.new('RGB', (4 * 258, 4 * 370), '#dce5eb')
            draw = ImageDraw.Draw(sheet)
            for j, (number, tile) in enumerate(tiles[offset:offset + 16]):
                x, y = (j % 4) * 258 + 10, (j // 4) * 370 + 24
                sheet.paste(tile, (x, y))
                draw.text((x, y - 18), f'Page {number}', fill='#162b3a')
            sheet.save(output / f'contact_{offset // 16 + 1:02d}.png')
    pdf.close()
    return report


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--pdf', action='store_true')
    parser.add_argument('--check', action='store_true')
    parser.add_argument('--render', action='store_true')
    parser.add_argument('--browser-no-sandbox', action='store_true',
                        help='For restricted Windows hosts where Chromium sandbox subprocesses cannot start; local authored HTML only.')
    args = parser.parse_args()
    files = chapter_files()
    source = make_markdown(files)
    rendered_html = make_html(source)
    (BASE / 'DRONE_BUILD_MANUAL.md').write_text(source, encoding='utf-8')
    (BASE / 'DRONE_BUILD_MANUAL.html').write_text(rendered_html, encoding='utf-8')
    ids = set(re.findall(r'\bid="([^"]+)"', rendered_html))
    missing_anchors = sorted(set(re.findall(r'href="#([^"]+)"', rendered_html)) - ids)
    report = {'chapters': [p.name for p in files], 'word_count': len(source.split()),
              'image_references': len(re.findall(r'!\[', source)), 'link_errors': check_links(files, source),
              'missing_internal_anchors': missing_anchors}
    version = re.search(r'Phiên bản sách ([0-9.]+)', source)
    report['book_version'] = version.group(1) if version else 'unspecified'
    build_inputs = [BASE / 'front_matter.md', BASE / 'appendices.md',
                    BASE / 'tools' / 'build_book.py', BASE / 'tools' / 'requirements.txt']
    report['build_input_sha256'] = {p.relative_to(BASE).as_posix(): hashlib.sha256(p.read_bytes()).hexdigest()
                                     for p in build_inputs if p.exists()}
    report['chapter_sources'] = {p.name: {'sha256': hashlib.sha256(p.read_bytes()).hexdigest(),
                                        'words': len(p.read_text(encoding='utf-8').split())} for p in files}
    report['design_sha256'] = hashlib.sha256((BASE / 'DESIGN.md').read_bytes()).hexdigest()
    report['example_sha256'] = {p.name: hashlib.sha256(p.read_bytes()).hexdigest()
                                for p in sorted((BASE / 'examples').iterdir()) if p.is_file()}
    report['svg_xml_errors'] = []
    svg_files = sorted((BASE / 'figures').glob('*.svg'))
    report['svg_figures'] = [p.name for p in svg_files]
    report['figure_sha256'] = {p.name: hashlib.sha256(p.read_bytes()).hexdigest() for p in svg_files}
    for path in svg_files:
        try:
            ET.parse(path)
        except ET.ParseError as error:
            report['svg_xml_errors'].append(f'{path.name}: {error}')
    if args.pdf:
        print_pdf(args.browser_no_sandbox)
    if args.check and (BASE / 'DRONE_BUILD_MANUAL.pdf').exists():
        report['pdf'] = inspect_pdf(args.render)
    report['artifact_sha256'] = {name: hashlib.sha256((BASE / name).read_bytes()).hexdigest()
                                for name in ['DRONE_BUILD_MANUAL.md', 'DRONE_BUILD_MANUAL.html',
                                             'DRONE_BUILD_MANUAL.pdf'] if (BASE / name).exists()}
    (BASE / 'build').mkdir(exist_ok=True)
    (BASE / 'build' / 'validation.json').write_text(json.dumps(report, ensure_ascii=False, indent=2), encoding='utf-8')
    summary = {key: report[key] for key in ['word_count', 'image_references', 'link_errors',
                                          'missing_internal_anchors', 'svg_xml_errors']}
    summary.update(chapters=len(files), svg_figures=len(svg_files), report='build/validation.json')
    if 'pdf' in report:
        summary['pdf'] = {key: report['pdf'][key] for key in ['pages', 'bytes', 'empty_pages',
                                                           'replacement_character_count', 'text_outside_page']}
        summary['pdf']['chapter_bookmarks'] = len(report['pdf']['chapter_bookmarks'])
        summary['pdf']['internal_links'] = report['pdf']['internal_link_count']
        summary['pdf']['unresolved_internal_destinations'] = report['pdf']['unresolved_internal_destinations']
        summary['pdf']['rendered_pages'] = len(report['pdf']['rendered_pages'])
    print(json.dumps(summary, ensure_ascii=True, indent=2))
    if report['link_errors'] or report['missing_internal_anchors'] or report['svg_xml_errors']:
        raise SystemExit(1)
    if 'pdf' in report and any(report['pdf'][k] for k in ['empty_pages', 'replacement_character_count', 'text_outside_page',
                                                       'unresolved_internal_destinations']):
        raise SystemExit(1)
    if 'pdf' in report and len(report['pdf']['chapter_bookmarks']) != len(files):
        raise SystemExit('Missing PDF chapter bookmarks')


if __name__ == '__main__':
    main()
