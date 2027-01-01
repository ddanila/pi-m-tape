#!/usr/bin/env python3
"""Prepare article-only crops and run the existing local manual-ocr workflow."""

import argparse
import hashlib
import json
import os
from pathlib import Path
import shutil
import subprocess
import sys

from PIL import Image


ROOT = Path(__file__).resolve().parent
ENGINES = ('qwen8', 'glm', 'uocr', 'ppocr', 'tesseract')
REGIONS = {
    '1984-2-s5-resident': [
        (49, 55, 'right', (.52, .035, .96, .93)),
        (50, 56, 'left', (.055, .025, .515, .93)),
        (50, 56, 'right', (.51, .025, .99, .93)),
        (51, 57, 'left', (.09, .035, .525, .925)),
        (51, 57, 'right', (.535, .035, .995, .93)),
    ],
    '1987-2-s5-diagnostics': [
        (14, 16, 'left', (.05, .52, .505, .93)),
        (14, 16, 'right', (.51, .035, .965, .93)),
        (15, 17, 'left', (.025, .035, .49, .95)),
        (15, 17, 'right', (.50, .035, .965, .95)),
        (16, 18, 'left', (.045, .03, .495, .94)),
        (16, 18, 'right', (.50, .03, .965, .94)),
        (17, 19, 'left', (.045, .035, .495, .93)),
        (17, 19, 'right', (.50, .035, .965, .445)),
    ],
}


def digest(path):
    return hashlib.sha256(path.read_bytes()).hexdigest()


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('action', choices=('prepare', 'read', 'export'))
    parser.add_argument('--manual-ocr', required=True, type=Path)
    parser.add_argument('--runs', required=True, type=Path)
    parser.add_argument('--index', type=Path)
    parser.add_argument('--tessdata', type=Path, default=os.environ.get('TESSDATA_PREFIX'))
    parser.add_argument('--engine', choices=ENGINES)
    args = parser.parse_args()
    if args.action == 'export' and args.tessdata is None:
        parser.error('export requires --tessdata or TESSDATA_PREFIX for model provenance')
    sys.path.insert(0, str(args.manual_ocr.resolve()))
    import quorum
    for slug, regions in REGIONS.items():
        for printed, scan, column, fractions in regions:
            name = f'page-{printed:03}-{column}'
            output = args.runs / slug / name
            if args.action == 'prepare':
                if args.index is None:
                    parser.error('prepare requires --index')
                if output.exists():
                    raise ValueError(f'refusing to overwrite {output}')
                source = args.index / 'article-pages' / f'МПСиС-{slug[:6]}-scan-{scan:03}' / 'input.png'
                output.mkdir(parents=True)
                with Image.open(source) as image:
                    width, height = image.size
                    bounds = [round(fractions[0] * width), round(fractions[1] * height),
                              round(fractions[2] * width), round(fractions[3] * height)]
                    image.crop(bounds).save(output / 'input.png')
                metadata = {'source': source.name, 'parent_sha256': digest(source),
                            'source_size': [width, height], 'crop_ltrb': bounds,
                            'scan': scan, 'printed': printed, 'column': column,
                            'image_sha256': digest(output / 'input.png')}
                (output / 'source.json').write_text(json.dumps(metadata, indent=2) + '\n')
            elif args.action == 'read':
                if args.engine is None:
                    parser.error('read requires --engine')
                print(slug, name, args.engine, flush=True)
                quorum.read(output, args.engine, args.manual_ocr / 'models', tessdata=args.tessdata)
            else:
                for engine in ENGINES:
                    run = json.loads((output / engine / 'run.json').read_text())
                    finish = run.get('finish', 'completed' if engine == 'ppocr' else None)
                    if finish not in ('stop', 'length', 'completed'):
                        raise ValueError(f'unknown completion status: {output / engine}')
                    reading = 'runaway.txt' if finish == 'length' else 'text.txt'
                    if not (output / engine / reading).is_file():
                        raise ValueError(f'incomplete reading: {output / engine}')
                anchor = next(engine for engine in ('qwen8', 'ppocr', 'glm', 'tesseract', 'uocr')
                              if (output / engine / 'text.txt').is_file())
                quorum.report(output, anchor, [], quorum.STRICT)
                destination = ROOT / slug / 'fresh-ocr' / name
                if destination.exists():
                    raise ValueError(f'refusing to overwrite {destination}')
                destination.mkdir(parents=True)
                for path in output.rglob('*'):
                    if path.is_file() and path.suffix in ('.txt', '.json', '.tsv'):
                        target = destination / path.relative_to(output)
                        target.parent.mkdir(parents=True, exist_ok=True)
                        shutil.copyfile(path, target)
                (destination / 'quorum.json').write_text(json.dumps({
                    'anchor': anchor, 'strict': quorum.STRICT,
                    'purpose': 'review aid only; not the readable edition',
                }, indent=2) + '\n')
        if args.action == 'export':
            provenance = {
                'server_models': json.loads((args.runs / 'server-models.json').read_text()),
                'tesseract': {
                    'version': subprocess.check_output(['tesseract', '--version'], text=True).splitlines()[0],
                    'rus.traineddata': digest(args.tessdata / 'rus.traineddata'),
                },
                'readings': {
                    str(path.parent.relative_to(ROOT / slug / 'fresh-ocr')):
                    json.loads(path.read_text()).get('finish', 'completed')
                    for path in sorted((ROOT / slug / 'fresh-ocr').glob('*/*/run.json'))
                },
                'manual_ocr_commit': subprocess.check_output(
                    ['git', '-C', str(args.manual_ocr), 'rev-parse', 'HEAD'], text=True).strip(),
                'scripts': {name: digest(args.manual_ocr / name)
                            for name in ('manual.py', 'quorum.py', 'ppocr.py')},
                'assets': {str(path.relative_to(ROOT / slug)): digest(path)
                           for path in sorted((ROOT / slug / 'fresh-ocr').rglob('*')) if path.is_file()},
            }
            (ROOT / slug / 'fresh-ocr.json').write_text(json.dumps(provenance, indent=2) + '\n')


if __name__ == '__main__':
    main()
