#!/usr/bin/env python3
"""Verify preserved source/OCR assets and local working-edition links."""

import hashlib
import json
from pathlib import Path
import re


ROOT = Path(__file__).resolve().parent
ENGINES = {'qwen8', 'glm', 'uocr', 'ppocr', 'tesseract'}
ARTICLES = {'1984-2-s5-resident': (49, 51, 55, 5),
            '1987-2-s5-diagnostics': (14, 17, 16, 8)}


def verify_assets(directory, assets):
    for relative, expected in assets.items():
        path = (directory / relative).resolve()
        assert path.is_relative_to(directory.resolve()), relative
        assert hashlib.sha256(path.read_bytes()).hexdigest() == expected, path
    return len(assets)


def main():
    assets = readings = truncated = 0
    for slug, (first, last, scan, crops) in ARTICLES.items():
        directory = ROOT / slug
        source = json.loads((directory / 'source.json').read_text())
        assets += verify_assets(directory, source['files'])
        assert source['printed_pages'] == [first, last]
        pages = source['pages']
        assert [page['printed'] for page in pages] == list(range(first, last + 1))
        assert [page['source_scan_one_based'] for page in pages] == list(range(scan, scan + len(pages)))
        assert [page['pdf_page_one_based'] for page in pages] == list(range(1, len(pages) + 1))
        fresh = json.loads((directory / 'fresh-ocr.json').read_text())
        assets += verify_assets(directory, fresh['assets'])
        assert len(fresh['server_models']) == 4
        assert len(fresh['tesseract']['rus.traineddata']) == 64
        assert len(fresh['readings']) == crops * len(ENGINES)
        regions = sorted((directory / 'fresh-ocr').glob('page-*'))
        assert len(regions) == crops
        for region in regions:
            metadata = json.loads((region / 'source.json').read_text())
            page = next(page for page in pages if page['printed'] == metadata['printed'])
            assert metadata['scan'] == page['source_scan_one_based']
            assert metadata['parent_sha256'] == page['rendered_input_sha256']
            left, top, right, bottom = metadata['crop_ltrb']
            width, height = metadata['source_size']
            assert 0 <= left < right <= width and 0 <= top < bottom <= height
            assert {path.parent.name for path in region.glob('*/run.json')} == ENGINES
            for engine in ENGINES:
                run = json.loads((region / engine / 'run.json').read_text())
                finish = run.get('finish', 'completed' if engine == 'ppocr' else None)
                assert finish in ('stop', 'length', 'completed')
                assert fresh['readings'][f'{region.name}/{engine}'] == finish
                filename = 'runaway.txt' if finish == 'length' else 'text.txt'
                assert (region / engine / filename).stat().st_size
                if finish == 'length':
                    assert not (region / engine / 'text.txt').exists()
                    truncated += 1
                readings += 1
            assert (region / 'consensus.txt').stat().st_size
            assert (region / 'check.tsv').read_text().startswith('position\tanchor\t')
    documents = [*ROOT.glob('*.md'), *ROOT.glob('*/article.md'), *ROOT.glob('*/diagrams.md')]
    for document in documents:
        content = document.read_text()
        assert content.count('```') % 2 == 0, document
        assert '\u00ad' not in content, document
        for destination in re.findall(r'\]\(([^)]+)\)', content):
            if '://' not in destination:
                target = destination.split('#')[0]
                assert not target or (document.parent / target).exists(), (document, destination)
    print(f'{assets} archived hashes verified; 7 pages; {readings} fresh model attempts '
          f'({truncated} token-limit outputs excluded); readable-edition links pass')


if __name__ == '__main__':
    main()
