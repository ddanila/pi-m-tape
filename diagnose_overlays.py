#!/usr/bin/env python3
"""Compare logical overlay traces; this is not a cycle-accurate S5 model."""

import argparse
import hashlib
import json
from pathlib import Path

from check_overlays import ENTRY, expected, run


ROOT = Path(__file__).resolve().parent
CASES = ROOT / 'diagnostic_cases.json'


def load_cases():
    cases = json.loads(CASES.read_text())
    if len({case['name'] for case in cases}) != len(cases):
        raise ValueError('duplicate diagnostic case name')
    for case in cases:
        if case['slot'] not in ENTRY:
            raise ValueError('unknown overlay')
        values = [case['r6'], case['r7'], *case['xm'], *case['xm'].values(), *case['readings']]
        if any(not 0 <= int(value, 16) <= 0xFFFF for value in values):
            raise ValueError('case contains a non-word value')
    return cases


def execute(case, overrides=None, traced=True):
    initial = {int(address, 16): int(value, 16) for address, value in case['xm'].items()}
    readings = [int(value, 16) for value in case['readings']]
    r6, r7 = int(case['r6'], 16), int(case['r7'], 16)
    wanted = dict(initial)
    want_exit, want_outputs = expected(case['slot'], r6, r7, wanted, readings)
    memory, seen = dict(initial), set()
    trace = [] if traced else None
    exit_pc, registers, log = run(case['slot'], r6, r7, memory, readings, seen,
                                 trace=trace, overrides=overrides, limit=100000)
    outputs = [event for event in log if event[0] in ('write', 0xFF78)]
    return {
        'name': case['name'], 'slot': case['slot'],
        'matches_semantic_oracle': (exit_pc, outputs, memory) == (want_exit, want_outputs, wanted),
        'exit': exit_pc, 'expected_exit': want_exit, 'registers': registers[:16],
        'xm': {f'{address:04X}': value for address, value in sorted(memory.items())},
        'log': log, 'instructions_seen': len(seen), 'trace': trace,
    }


def first_difference(reference, candidate):
    for index in range(max(len(reference), len(candidate))):
        before = reference[index] if index < len(reference) else None
        after = candidate[index] if index < len(candidate) else None
        if before != after:
            return {'index': index, 'reference': before, 'candidate': after}
    return None


def external_trace(trace):
    kinds = {'xm-read', 'xm-write', 'memory-write', 'device-read', 'device-write',
             'device-command', 'exit'}
    return [{key: event[key] for key in ('kind', 'address', 'value') if key in event}
            for event in trace if event['kind'] in kinds]


def compare(case, overrides):
    reference = execute(case)
    if not reference['matches_semantic_oracle']:
        raise ValueError(f"baseline fails semantic oracle: {case['name']}")
    candidate = execute(case, overrides)
    return {
        'case': case['name'],
        'patches': {f'{address:04X}': f'{value:04X}' for address, value in sorted(overrides.items())},
        'first_trace_difference': first_difference(reference['trace'], candidate['trace']),
        'first_external_difference': first_difference(external_trace(reference['trace']),
                                                     external_trace(candidate['trace'])),
        'reference_matches_semantic_oracle': reference['matches_semantic_oracle'],
        'candidate_matches_semantic_oracle': candidate['matches_semantic_oracle'],
        'reference_exit': reference['exit'], 'candidate_exit': candidate['exit'],
    }


def parse_patches(values):
    result = {}
    for value in values:
        address_text, word_text = value.split('=')
        address, word = int(address_text, 16), int(word_text, 16)
        if address in result or not 0 <= word <= 0xFFFF:
            raise ValueError('duplicate patch address or invalid word')
        result[address] = word
    return result


def envelope(result):
    return {
        'schema': 1,
        'scope': 'logical events, not hardware bus cycles; resident ROM and devices are stand-ins',
        'memory_sha256': hashlib.sha256((ROOT / 'memory.txt').read_bytes()).hexdigest(),
        'cases_sha256': hashlib.sha256(CASES.read_bytes()).hexdigest(),
        'emulator_sha256': hashlib.sha256((ROOT / 'check_overlays.py').read_bytes()).hexdigest(),
        'result': result,
    }


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('action', choices=('check', 'trace', 'compare'))
    parser.add_argument('--case', choices=[case['name'] for case in load_cases()])
    parser.add_argument('--patch', action='append', default=[], metavar='TAPE_WORD=VALUE',
                        help='hexadecimal, in-memory only; compare mode only')
    parser.add_argument('--output', type=Path, help='new JSON file; existing files are not overwritten')
    args = parser.parse_args()
    if args.patch and args.action != 'compare':
        parser.error('--patch requires compare')
    if args.action != 'check' and not args.case:
        parser.error('trace and compare require --case')
    cases = [case for case in load_cases() if args.case is None or case['name'] == args.case]
    status = 0
    if args.action == 'check':
        result = []
        for case in cases:
            execution = execute(case, traced=False)
            result.append({key: execution[key] for key in
                           ('name', 'matches_semantic_oracle', 'exit', 'instructions_seen')})
        status = int(not all(item['matches_semantic_oracle'] for item in result))
    elif args.action == 'trace':
        result = execute(cases[0])
        status = int(not result['matches_semantic_oracle'])
    else:
        result = compare(cases[0], parse_patches(args.patch))
        status = int(result['first_trace_difference'] is not None)
    payload = json.dumps(envelope(result), ensure_ascii=False, indent=2) + '\n'
    if args.output:
        with args.output.open('x', encoding='utf-8') as output:
            output.write(payload)
        print(f'{args.output}: {"difference/failure" if status else "pass"}')
    else:
        print(payload, end='')
    return status


if __name__ == '__main__':
    raise SystemExit(main())
