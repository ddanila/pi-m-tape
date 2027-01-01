#!/usr/bin/env python3
"""Check the archived page selections and local references in the MPSS editions."""

from hashlib import sha256
from pathlib import Path
import re

ROOT = Path(__file__).resolve().parent
SCANS = {
    '1984-2-s5-resident': 'e5f3b889a16b58c69a569bac6f2d3fcf7dba6262f42310e75687a415871acb59',
    '1987-2-s5-diagnostics': '19962ab56eb9f2a6d33eb92a323c0f9915262319f5f3488427b7dae19e33075b',
}


def check_document(document):
    text = document.read_text(encoding='utf-8')
    assert text.count('```') % 2 == 0 and '\u00ad' not in text, document
    notes = re.findall(r'^\[\^(\w+)\]:', text, re.MULTILINE)
    references = re.findall(r'\[\^(\w+)\]', re.sub(r'^\[\^\w+\]:', '', text, flags=re.MULTILINE))
    assert len(notes) == len(set(notes)) and set(notes) == set(references), document
    for link in re.findall(r'\]\(([^)]+)\)', text):
        if '://' in link:
            continue
        path, _, anchor = link.partition('#')
        if path:
            assert (document.parent / path).exists(), (document, link)
        elif anchor:
            assert f'id="{anchor}"' in text, (document, link)


def main():
    for name, digest in SCANS.items():
        directory = ROOT / name
        pdf = directory / 'scans.pdf'
        assert sha256(pdf.read_bytes()).hexdigest() == digest, pdf
        check_document(directory / 'article.md')
    for document in ROOT.glob('*.md'):
        check_document(document)
    print('Both scan hashes, local links and footnotes verified.')


if __name__ == '__main__':
    main()
