#!/usr/bin/env python3
"""Merge Rechko Bulgarian definitions and Kaikki English glosses without conflating languages."""
import argparse
import json
import re
from collections import defaultdict
from pathlib import Path

WORD = re.compile(r"^[А-Яа-яЍѝ]+(?:[- ][А-Яа-яЍѝ]+)*$")

def clean(s):
    return s.strip() if isinstance(s, str) else ""

def add_unique(target, values):
    for value in values:
        value = clean(value)
        if value and value not in target:
            target.append(value)

def main():
    p = argparse.ArgumentParser()
    p.add_argument('--rechko', required=True)
    p.add_argument('--kaikki')
    p.add_argument('--out', default='output/dictionary_merged.jsonl')
    args = p.parse_args()
    entries = defaultdict(lambda: {'bg': [], 'en': [], 'forms': set(), 'sources': set()})
    stats = defaultdict(int)

    def load(path, source):
        with open(path, encoding='utf-8') as stream:
            for line in stream:
                try:
                    row = json.loads(line)
                except json.JSONDecodeError:
                    stats[source + '_invalid_json'] += 1
                    continue
                if not isinstance(row, dict) or (source == 'kaikki' and row.get('lang_code') not in (None, 'bg')):
                    continue
                word = clean(row.get('base_word') or row.get('word'))
                if not WORD.fullmatch(word):
                    stats[source + '_invalid_word'] += 1
                    continue
                key = word.casefold()
                entry = entries[key]
                entry.setdefault('word', word)
                entry['sources'].add(source)
                stats[source + '_rows'] += 1
                if source == 'rechko':
                    add_unique(entry['bg'], [row.get('meaning')])
                    raw_forms = row.get('derivative_forms') or []
                else:
                    glosses = []
                    for sense in row.get('senses', []) or []:
                        if isinstance(sense, dict):
                            glosses.extend(sense.get('glosses', []) or [])
                    add_unique(entry['en'], glosses)
                    raw_forms = row.get('forms') or []
                if isinstance(raw_forms, str):
                    raw_forms = [raw_forms]
                entry['forms'].add(word)
                for form in raw_forms:
                    candidate = clean(form if isinstance(form, str) else form.get('form') if isinstance(form, dict) else '')
                    if WORD.fullmatch(candidate):
                        entry['forms'].add(candidate)

    load(args.rechko, 'rechko')
    baseline = set(entries)
    if args.kaikki:
        load(args.kaikki, 'kaikki')
    out = Path(args.out)
    out.parent.mkdir(parents=True, exist_ok=True)
    with out.open('w', encoding='utf-8') as stream:
        for key in sorted(entries):
            e = entries[key]
            obj = {'base_word': e['word'], 'definitions_bg': e['bg'], 'definitions_en': e['en'],
                   'derivative_forms': sorted(e['forms']), 'sources': sorted(e['sources'])}
            stream.write(json.dumps(obj, ensure_ascii=False) + '\n')
    report = {'rechko_rows': stats['rechko_rows'], 'rechko_unique_lemmas': len(baseline),
              'kaikki_rows': stats['kaikki_rows'], 'new_lemmas_from_kaikki': len(entries) - len(baseline),
              'total_unique_lemmas': len(entries),
              'with_bulgarian_definition': sum(bool(e['bg']) for e in entries.values()),
              'with_english_gloss': sum(bool(e['en']) for e in entries.values()),
              'with_any_explanation': sum(bool(e['bg'] or e['en']) for e in entries.values()),
              'total_distinct_inflected_spellings': len(set(f for e in entries.values() for f in e['forms'])),
              'invalid_json': stats['rechko_invalid_json'] + stats['kaikki_invalid_json'],
              'excluded_nonstandard_headwords': stats['rechko_invalid_word'] + stats['kaikki_invalid_word']}
    print(json.dumps(report, ensure_ascii=False, indent=2))

if __name__ == '__main__':
    main()
