#!/usr/bin/env python3
"""Merge compatible Bulgarian JSONL dictionary sources using Python standard library."""
import argparse
import json
import pathlib
import re
from collections import defaultdict

BG = re.compile(r'^[А-Яа-яЍѝ]+(?:[- ][А-Яа-яЍѝ]+)*$')

def text(v):
    if isinstance(v, str):
        return v.strip()
    return ''

def definitions(row):
    result = []
    if text(row.get('meaning')):
        result.append(text(row['meaning']))
    for sense in row.get('senses', []) or []:
        if not isinstance(sense, dict):
            continue
        for gloss in sense.get('glosses', []) or []:
            if text(gloss):
                result.append(text(gloss))
    return result

def forms(row):
    raw = row.get('derivative_forms', row.get('forms', [])) or []
    if isinstance(raw, str):
        raw = [raw]
    out = []
    for item in raw:
        form = text(item if isinstance(item, str) else item.get('form') if isinstance(item, dict) else '')
        if form and BG.fullmatch(form):
            out.append(form)
    return out

def main():
    ap = argparse.ArgumentParser()
    ap.add_argument('inputs', nargs='+')
    ap.add_argument('--out', default='dictionary_merged.jsonl')
    args = ap.parse_args()
    entries = defaultdict(lambda: {'definitions': [], 'forms': set(), 'sources': set()})
    counts = defaultdict(int)
    for file in args.inputs:
        path = pathlib.Path(file)
        with path.open(encoding='utf-8') as f:
            for line in f:
                try:
                    row = json.loads(line)
                except json.JSONDecodeError:
                    counts['invalid_json'] += 1
                    continue
                if not isinstance(row, dict):
                    continue
                if row.get('lang_code') not in (None, 'bg'):
                    continue
                word = text(row.get('base_word') or row.get('word'))
                if not BG.fullmatch(word):
                    counts['invalid_word'] += 1
                    continue
                key = word.casefold()
                entry = entries[key]
                entry['word'] = entry.get('word', word)
                entry['forms'].update(forms(row))
                entry['forms'].add(word)
                entry['sources'].add(path.name)
                for d in definitions(row):
                    if d not in entry['definitions']:
                        entry['definitions'].append(d)
                counts['input_entries'] += 1
    output = pathlib.Path(args.out)
    with output.open('w', encoding='utf-8') as f:
        for key in sorted(entries):
            entry = entries[key]
            obj = {'base_word': entry['word'], 'meanings': entry['definitions'],
                   'derivative_forms': sorted(entry['forms']), 'sources': sorted(entry['sources'])}
            f.write(json.dumps(obj, ensure_ascii=False) + '\n')
    print(json.dumps({'input_entries': counts['input_entries'], 'unique_lemmas': len(entries),
                      'with_definition': sum(bool(e['definitions']) for e in entries.values()),
                      'invalid_json': counts['invalid_json'], 'invalid_word': counts['invalid_word']}, indent=2))

if __name__ == '__main__':
    main()
