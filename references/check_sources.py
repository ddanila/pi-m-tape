#!/usr/bin/env python3
"""Check archived sources, article boundaries, scan links and factory tables."""
import argparse
from hashlib import sha256
from pathlib import Path
import re
import subprocess

from mpss.check_references import check_document

ROOT = Path(__file__).resolve().parent
ISSUES = [
    ('1978-5', '30-32 33-34 35-36 37-38 38-39',
     'e7c7ff835d3530e2e1d38c0ee22020b88df64f3cd7908746f9258384f29e1d32',
     'd3fc03d6dea0335f3b3df73d9812f94a67a31231428351254c2ba1ff77145311'),
    ('1979-11-12', '09-12 26-27 46-48 48-49 49-50 51 103-105 108-114 114-116 116-117 118-119 119-121',
     '3f508593aec53351c0c294dd2009f48062d7190a59be45d4c95ca2db1a99fbe7',
     'cb2583d7ad86c69e8859fb49c6e3593f1e3cc174b43f0d1b29c1754c6e6f318c'),
    ('1979-6', '29-33',
     '7ce16e286cccdce09064aca8a5adec0e0550dfefd699dec516711d8e19b2767d',
     'd167bb2ba4beac71c1e39842eb5c9793541544e366f4832bb9e7c686c42fabcc'),
    ('1983-3', '31-32 53-54',
     'ee29d87fd2e5080f09d6ebabd148a5c1560415acbdb2df34e69c3c88e2e60c04',
     '5ae742d3d3919d5eeb084dfbbac59bb19dd257064bd6be7c3efba74cf079e493'),
]


def raster(pdf, page):
    cmd = ['pdftoppm', '-singlefile', '-r', '300', '-f', str(page), str(pdf)]
    return sha256(subprocess.check_output(cmd)).digest()


def check_text(path):
    check_document(path)
    text = path.read_text(encoding='utf-8')
    prose = re.sub(r'^\d+\) ', '', text, flags=re.M)
    for left, right in ['()', '[]', '«»']:
        assert prose.count(left) == prose.count(right), (path, left)
    for table in re.findall(r'(?m)(?:^\|.*\|$\n)+', text):
        assert len({row.count('|') for row in table.splitlines()}) == 1, path
    return text


def check_reader_sources(index):
    files = set()
    for entry in (ROOT / 'reader.sha256').read_text().splitlines():
        digest, name = entry.split()
        assert name not in files
        assert sha256((ROOT / name).read_bytes()).hexdigest() == digest, name
        files.add(name)
    for number, count in [(1119030, 5), (1132280, 7), (1275472, 8), (1656557, 12)]:
        path = f'rostov/{number}.md'
        assert path in index
        article = check_text(ROOT / path)
        pdf = f'SU{number}A1.pdf'
        files.remove('rostov/' + pdf)
        pages = re.findall(re.escape(pdf) + r'#page=(\d+)', article)
        assert set(map(int, pages)) == set(range(1, count + 1)), number
    assert 'rum1970/control.md' in index
    book = check_text(ROOT / 'rum1970/control.md')
    assert files == {f'rum1970/{n}.webp' for n in range(242, 264)}
    assert all(f'({Path(name).name})' in book for name in files)
    print('Four patent PDFs and 22 textbook scans verified with reading edition links.')


def main(originals, guap=None, audit=None):
    assert len(originals) in (0, 2, 4), 'supply the first two or all four issues in README order'
    index = (ROOT / 'README.md').read_text(encoding='utf-8')
    for path in ROOT.glob('*.md'):
        check_document(path)
    check_reader_sources(index)
    usk = ROOT / 'usk6'
    for name, digest in {
        '173-179.pdf': '7b7a61d9cbc00fbf4c538889c21c2c3d85e0f23308536f454d9b73ecfb214927',
        'audit.pdf': '3e97fd62cba72b9a47fb26aac897a3a82f3807ca0391f7e40d799eb81608a65a',
        '392.webp': 'af1b02745238e1b9859104857d2212c6718abc61d91602473337fdecf154583c',
        '393.webp': 'e2ee998ec8f5209a36347564ea4605b59cb05cd8db00e6e649fb4cc469635da3',
        '394.webp': '3cb51afbe48d61c74d594fbe9046c24d2eaa3b936d0971b5f5af7d333386d468',
        '395.webp': '5a899cd321d9c8d87a030b094daef8db8c6a51bd6c4d7411cd25d0ab135ebb29',
        '396.webp': '3cae2414ac866ba40a29b0e0048052424d82b4b0e745a40fc3a565cb2eb09004',
        '397.webp': 'cca20d333db1da395b9b27288f054798925318abd4d2b86b224929605dcd01ac',
    }.items():
        assert sha256((usk / name).read_bytes()).hexdigest() == digest, name
    for original, name, pages in [(guap, '173-179.pdf', range(173, 180)),
                                  (audit, 'audit.pdf', [1, 66])]:
        if original is not None:
            assert sha256(original.read_bytes()).hexdigest() in index, name
            for n, page in enumerate(pages, 1):
                assert raster(usk / name, n) == raster(original, page), (name, page)
            print(name, len(pages), 'pages matched at 300 dpi')
    mk = check_text(usk / 'mk.md')
    assert all(f'173-179.pdf#page={i}' in mk for i in (1, 3, 4, 5, 6, 7))
    check_text(usk / 'history.md')
    table = check_text(usk / 'card.md')
    ranges = re.findall(r'^\| (\d+)(?:–(\d+))? \|', table, re.M)
    assert [(int(a), int(b or a)) for a, b in ranges] == [
        (1, 1), (2, 6), (7, 11), (12, 13), (14, 16), (17, 18), (19, 23), (24, 80)]
    print('УСК-6 source hashes, links and card columns 1–80 verified.')
    book = ROOT / 'galperin'
    assert sha256((book / 'scan.djvu').read_bytes()).hexdigest() == (
        '6b21db6f54c84d507f690a9f3cd706c182b08ccd22a941a055a95cca69f3dcf5')
    check_text(book / 'book.md')
    manual = ROOT / 's5-12'
    assert sha256((manual / 'scans.djvu').read_bytes()).hexdigest() == (
        'f7f6bcbc8dd59f588ea0321d7e2490ccce7e3a4d356e39cd5e3eed764ecb2520')
    assert sha256((manual / 'commands.pdf').read_bytes()).hexdigest() == (
        '34a3b790fe39b3fbf81619527fcc2dcc3189a3dd08d7b28f4cc30d6569a37f3d')
    commands = check_text(manual / 'commands.md')
    frames = {int(n) for n in re.findall(r'commands\.pdf#page=(\d+)', commands)}
    assert frames == set(range(1, 41)), sorted(set(range(1, 41)) - frames)
    text = check_text(manual / 'manual.md')
    ie, to = text.split('# Техническое описание · 3.035.315 ТО')
    for section, counts in [(ie, [2, 3, 1, 3, 7, 5, 11, 3, 0, 7]),
                            (to, [3, 2, 18, 8, 12, 8, 7])]:
        expected = [f'{i}.{j}.' for i, count in enumerate(counts, 1) for j in range(1, count + 1)]
        assert re.findall(r'^(?:### )?(\d+\.\d+\.) ', section, re.M) == expected
    buses = re.findall(r'^\| (\d+) \| ХС[1-4]:[АБ]\d+ \| [^|]+ \| [^|]+ \|$', text, re.M)
    assert list(map(int, buses)) == list(range(1, 131))
    for i, (issue, articles, digest, source_digest) in enumerate(ISSUES):
        directory = ROOT / 'ep' / issue
        pdf = directory / 'scans.pdf'
        assert sha256(pdf.read_bytes()).hexdigest() == digest, issue
        assert {p.stem for p in directory.glob('*.md')} == set(articles.split())
        pages = []
        for name in articles.split():
            path = directory / (name + '.md')
            assert str(path.relative_to(ROOT)) in index
            text = check_text(path)
            bounds = list(map(int, name.split('-')))
            pages.extend(p for p in range(bounds[0], bounds[-1] + 1) if p not in pages)
            assert f'(scans.pdf#page={pages.index(bounds[0]) + 1})' in text, name
            assert text.count('Статья поступила') == int(name != '51'), name
        if i < len(originals):
            source = Path(originals[i])
            assert sha256(source.read_bytes()).hexdigest() == source_digest
            for n, p in enumerate(pages, 1):
                assert raster(pdf, n) == raster(source, p + (3 if issue == '1983-3' else 2)), (issue, p)
        print(issue, len(articles.split()), 'texts,', len(pages), 'pages',
              'matched at 300 dpi' if i < len(originals) else 'in checked selection')
    print('1980 book, factory scans, 40 command book frames, 130 bus rows, journal hashes and local links verified.')


if __name__ == '__main__':
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('issues', nargs='*', help='original journal PDFs in README order')
    parser.add_argument('--guap', type=Path, help='complete 2011 textbook')
    parser.add_argument('--audit', type=Path, help='complete 2017 audit')
    args = parser.parse_args()
    main(args.issues, args.guap, args.audit)
