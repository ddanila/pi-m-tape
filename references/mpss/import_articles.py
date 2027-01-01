#!/usr/bin/env python3
"""Import the two user-provided MPSS article packages without rerunning OCR."""

import argparse
import hashlib
import json
from pathlib import Path
import shutil

import pymupdf as fitz


ROOT = Path(__file__).resolve().parent
ARTICLES = (
    ('1984-2-s5-resident', 49, 51, 55,
     'Стандартное резидентное программное обеспечение микроЭВМ «Электроника С5»',
     ['М. А. Алексеевский', 'Ю. А. Маслеников', 'В. Ф. Петренко', 'А. В. Шебаршин']),
    ('1987-2-s5-diagnostics', 14, 17, 16,
     'Программное обеспечение комплекса функционального диагностирования микроЭВМ «Электроника С5-21М»',
     ['И. З. Коминаров', 'Л. В. Молодцова', 'А. В. Самощенко',
      'С. В. Теплинский', 'А. А. Школа']),
)


def sha256(path):
    digest = hashlib.sha256()
    with path.open('rb') as stream:
        for chunk in iter(lambda: stream.read(1024 * 1024), b''):
            digest.update(chunk)
    return digest.hexdigest()


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('index', type=Path, help='local MPSS-index directory')
    parser.add_argument('magazines', type=Path, help='local original magazine collection')
    args = parser.parse_args()
    for slug, first, last, first_scan, title, authors in ARTICLES:
        destination = ROOT / slug
        if destination.exists():
            raise SystemExit(f'refusing to overwrite {destination}')
        destination.mkdir()
        issue = slug[:6]
        year = issue[:4]
        suffix = 'pdf' if year == '1984' else 'djvu'
        source = args.magazines / year / f'МПСиС-{issue}.{suffix}'
        package = args.index / 'articles' / slug
        shutil.copyfile(package / 'source.json', destination / 'original-selection.json')
        source_pdf = package / 'scans-searchable.pdf'
        manifest = {
            'title': title, 'authors': authors, 'issue': issue,
            'printed_pages': [first, last],
            'source_file': source.name, 'source_sha256': sha256(source),
            'input_pdf_sha256': sha256(source_pdf),
            'page_mapping_review': 'printed footers and article boundaries checked visually',
            'ocr_status': 'unreviewed raw readings; claims in the adoption notes checked against scans',
            'pages': [], 'files': {},
        }
        output_pdf = destination / 'scans.pdf'
        with fitz.open(source_pdf) as incoming, fitz.open() as outgoing:
            outgoing.insert_pdf(incoming, from_page=0, to_page=last - first)
            outgoing.set_metadata({'title': title, 'author': '; '.join(authors),
                                   'subject': f'МПСС {issue}, pp. {first}–{last}; unreviewed OCR layer'})
            outgoing.save(output_pdf, garbage=4, deflate=True)
            with fitz.open(output_pdf) as saved:
                if saved.page_count != last - first + 1:
                    raise ValueError('incorrect PDF page count')
                for index, page in enumerate(saved):
                    if not page.get_text().strip() or not page.get_images():
                        raise ValueError('missing scan or OCR layer')
                    if page.get_pixmap().samples != incoming[index].get_pixmap().samples:
                        raise ValueError('PDF extraction changed the rendered page')
        article = [f'# {title}', '', '; '.join(authors), '',
                   f'МПСС {issue}, printed pp. {first}–{last}.', '',
                   '**Unreviewed OCR, not a corrected edition.** The full-page scans are authoritative.',
                   'Adjacent articles and diagram fragments remain in the raw readings.',
                   '[Scans](scans.pdf) · [Reviewed adoption notes](../RECONSTRUCTION.md)', '']
        for offset, printed in enumerate(range(first, last + 1)):
            scan = first_scan + offset
            page_source = args.index / 'article-pages' / f'МПСиС-{issue}-scan-{scan:03}'
            page_destination = destination / 'ocr' / f'page-{printed:03}'
            page_destination.mkdir(parents=True)
            for name in ('preliminary.txt', 'text.txt', 'preliminary.json', 'complete.json'):
                shutil.copyfile(page_source / name, page_destination / name)
            for column in ('left', 'right'):
                for name in ('source.json', 'review.json', 'ppocr/text.txt', 'ppocr/run.json',
                             'ppocr/regions.json', 'tesseract/text.txt', 'tesseract/run.json'):
                    source_file = page_source / column / name
                    if source_file.exists():
                        target = page_destination / column / name
                        target.parent.mkdir(parents=True, exist_ok=True)
                        shutil.copyfile(source_file, target)
            manifest['pages'].append({
                'printed': printed, 'source_scan_one_based': scan, 'pdf_page_one_based': offset + 1,
                'rendered_input_sha256': sha256(page_source / 'input.png'),
            })
            article.extend([f'## Printed p. {printed}', '',
                            f'[Scan](scans.pdf#page={offset + 1}) · '
                            f'[Full-page OCR](ocr/page-{printed:03}/preliminary.txt)', '',
                            '```text', (page_source / 'text.txt').read_text().rstrip(), '```', ''])
        (destination / 'ocr-draft.md').write_text('\n'.join(article), encoding='utf-8')
        for path in sorted(destination.rglob('*')):
            if path.is_file():
                manifest['files'][str(path.relative_to(destination))] = sha256(path)
        (destination / 'source.json').write_text(
            json.dumps(manifest, ensure_ascii=False, indent=2) + '\n', encoding='utf-8')
        print(f'{slug}: {last - first + 1} pages, {output_pdf.stat().st_size} PDF bytes')


if __name__ == '__main__':
    main()
