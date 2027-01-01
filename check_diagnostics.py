#!/usr/bin/env python3
"""Check trace transparency, diagnostic fixtures, and a synthetic tape mutation."""

from copy import deepcopy

from check_overlays import ENTRY, mem, run
from disasm import CALLS, RUN
from diagnose_overlays import compare, execute, external_trace, first_difference, load_cases, parse_patches


def main():
    cases = load_cases()
    original_memory = dict(mem)
    original_cases = deepcopy(cases)
    assert {case['slot'] for case in cases} == set(ENTRY)
    calls = set()
    for case in cases:
        traced = execute(case)
        plain = execute(case, traced=False)
        assert traced['matches_semantic_oracle'], case['name']
        assert traced['matches_exchange_model'], traced['first_exchange_difference']
        assert traced['exchange_count'] == len(external_trace(traced['trace']))
        assert traced['trace'] and traced['trace'][-1]['kind'] == 'exit'
        assert [event['sequence'] for event in traced['trace']] == list(range(len(traced['trace'])))
        assert {key: value for key, value in traced.items() if key != 'trace'} == {
            key: value for key, value in plain.items() if key != 'trace'}
        assert traced == execute(case), case['name']
        assert compare(case, {})['first_trace_difference'] is None
        for event in traced['trace']:
            if event['kind'] == 'instruction':
                site = event['tape_address']
            elif event['kind'] == 'resident-enter':
                calls.add(site)
                assert event['address'] == CALLS[site][0]
                base, _ = ENTRY[case['slot']]
                assert event['registers'][2] == RUN + 2 * (site - base) + 4
            if event['kind'].startswith('device-'):
                assert event['source'] == 'stand-in'
                if event['kind'] not in ('device-command', 'device-wait'):
                    assert 0 <= event['value'] <= 0xFFFF
    assert calls == set(CALLS)
    assert calls == {a for a, w in mem.items() if w == 0xC120 and mem[a + 1] >= 0x1000}
    # A wrong selector still consumes the same synthetic reading. A timer
    # change still produces the same recorder words. Check both blind spots.
    by_name = {case['name']: case for case in cases}
    for name, patch, origin, kind in [
            ('ratio', {0x8F5: 0xE941}, 0x8F6, 'device-read'),
            ('ratio', {0x8FD: 0xA905}, 0x8FE, 'device-command'),
            ('record-results', {0x84F: 0x00F3}, 0x863, 'memory-write'),
            ('scan-five-inputs', {0x888: 0xB1B4}, 0x88C, 'memory-write')]:
        result = compare(by_name[name], patch)
        assert result['candidate_matches_semantic_oracle']
        assert not result['candidate_matches_exchange_model']
        mismatch = result['first_exchange_difference']
        assert mismatch['origin']['tape_address'] == origin, mismatch
        assert mismatch['candidate']['kind'] == kind
    case = next(case for case in cases if case['name'] == 'failure-outside-window')
    mutation = compare(case, {0x977: 0x049B})
    assert mutation['reference_matches_semantic_oracle']
    assert not mutation['candidate_matches_semantic_oracle']
    assert (mutation['reference_exit'], mutation['candidate_exit']) == (0x127E, 0x1282)
    difference = mutation['first_trace_difference']
    assert difference['reference']['tape_address'] == 0x977
    assert mutation['patch_rows'] == {'0977': 472}
    assert difference['reference']['film_row'] == 472
    assert difference['reference']['pc'] == 0x002E
    assert difference['reference']['word'] == 0x049C
    assert difference['candidate']['word'] == 0x049B
    assert mutation['first_external_difference']['candidate'] == {
        'kind': 'xm-read', 'address': 0x13, 'value': 0x2000}
    assert compare(case, {0x977: 0x049C})['first_trace_difference'] is None
    assert first_difference([], []) is None
    assert first_difference([1], []) == {'index': 0, 'reference': 1, 'candidate': None}
    assert first_difference([], [1]) == {'index': 0, 'reference': None, 'candidate': 1}
    assert first_difference([1, 2], [1, 3])['index'] == 1
    for overrides in ({0x800: 0}, {0x977: -1}, {0x977: 65536}):
        try:
            execute(case, overrides)
        except ValueError:
            pass
        else:
            raise AssertionError('invalid override accepted')
    for patches in (['977=49c', '977=49b'], ['977=10000'], ['not-a-patch']):
        try:
            parse_patches(patches)
        except ValueError:
            pass
        else:
            raise AssertionError('invalid patch syntax accepted')
    try:
        run(13, 0x10D, 0x3123, {}, [], set(), limit=1)
    except RuntimeError:
        pass
    else:
        raise AssertionError('instruction limit ignored')
    assert mem == original_memory and cases == original_cases
    print(f'{len(cases)} diagnostic fixtures pass; {len(calls)} resident call sites exercised; '
          'synthetic 0977 mutation localized at byte PC 002E; tape memory unchanged')


if __name__ == '__main__':
    main()
