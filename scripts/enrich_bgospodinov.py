#!/usr/bin/env python3
import argparse
import gzip
import json
import os
import re
from collections import defaultdict

def norm(s: str) -> str:
    if not s:
        return ""
    s = s.replace("\u00ad", "").replace("`", "")
    s = re.sub(r"[\u0300-\u036f]", "", s)
    return s.strip().lower()

def clean_rbe_html(html: str) -> str:
    if not html:
        return ""
    # Weiche Trennstriche entfernen (stören auf dem Kindle bei Anzeige & Suche)
    html = html.replace("\u00ad", "")
    # Escaped Quotes aus MySQL-Dump bereinigen
    html = html.replace('\\"', '"').replace("\\'", "'").replace("\\n", " ").replace("\\r", "")
    # Äußere <p>...</p> Tags optional etwas schlanker machen
    html = html.strip()
    return html

def parse_sql_tuples(values_str: str):
    tuples = []
    in_quote = False
    escape = False
    depth = 0
    start = -1
    for i, ch in enumerate(values_str):
        if escape:
            escape = False
            continue
        if ch == "\\":
            escape = True
            continue
        if ch == "'":
            in_quote = not in_quote
            continue
        if not in_quote:
            if ch == "(":
                if depth == 0:
                    start = i + 1
                depth += 1
            elif ch == ")":
                depth -= 1
                if depth == 0 and start != -1:
                    tuples.append(values_str[start:i])
                    start = -1
    return tuples

def split_fields(tuple_str: str):
    fields = []
    cur = []
    in_quote = False
    escape = False
    for ch in tuple_str:
        if escape:
            cur.append(ch)
            escape = False
            continue
        if ch == "\\":
            escape = True
            continue
        if ch == "'":
            in_quote = not in_quote
            continue
        if ch == "," and not in_quote:
            fields.append("".join(cur).strip())
            cur = []
            continue
        cur.append(ch)
    fields.append("".join(cur).strip())
    return fields

def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("--merged", required=True, help="Eingabe: output/merged.jsonl")
    parser.add_argument("--bgospodinov-dir", required=True, help="Pfad zu bgospodinov Repo")
    parser.add_argument("--out", required=True, help="Ausgabe: output/merged_v2.jsonl")
    parser.add_argument("--report", default="output/enrich_report.json")
    parser.add_argument("--max-forms-per-word", type=int, default=80,
                        help="Sicherheitslimit pro Grundwort, damit KindleGen MOBI7 stabil bleibt")
    args = parser.parse_args()

    # 1. Bestehende merged.jsonl in Dictionary laden (Key = normalisiertes Grundwort)
    entries = {}
    with open(args.merged, "r", encoding="utf-8") as f:
        for line in f:
            line = line.strip()
            if not line:
                continue
            obj = json.loads(line)
            key = norm(obj.get("base_word", ""))
            if not key:
                continue
            # Sets für schnelles Deduplizieren der Formen
            obj["_forms_set"] = {norm(x) for x in obj.get("derivative_forms", []) if norm(x)}
            entries[key] = obj

    initial_lemmas = len(entries)
    initial_forms = sum(len(e["_forms_set"]) for e in entries.values())

    # 2. db-rbe.sql.gz einlesen (neue literarische Definitionen hinzufügen)
    rbe_path = os.path.join(args.bgospodinov_dir, "resources/db-rbe.sql.gz")
    rbe_new_lemmas = 0
    rbe_enriched_existing = 0

    with gzip.open(rbe_path, "rt", encoding="utf-8", errors="replace") as f:
        for line in f:
            if not line.startswith("INSERT INTO `word` VALUES "):
                continue
            payload = line[len("INSERT INTO `word` VALUES "):]
            for tup in parse_sql_tuples(payload):
                fields = split_fields(tup)
                if len(fields) < 5:
                    continue
                raw_word = fields[1].replace("\u00ad", "").strip()
                key = norm(raw_word)
                if not key:
                    continue
                defn = clean_rbe_html(fields[4])
                if not defn:
                    continue

                if key in entries:
                    # Nur anhängen, wenn es nicht schon eine sehr ähnliche RBE-Definition gibt
                    if "rbe" not in entries[key].get("sources", []):
                        entries[key].setdefault("definitions_bg", []).append(defn)
                        entries[key].setdefault("sources", []).append("rbe")
                        rbe_enriched_existing += 1
                else:
                    entries[key] = {
                        "base_word": raw_word.lower(),
                        "definitions_bg": [defn],
                        "definitions_en": [],
                        "derivative_forms": [key],
                        "sources": ["rbe"],
                        "_forms_set": {key},
                    }
                    rbe_new_lemmas += 1

    # 3. db-rechko.sql.gz – Durchlauf 1: word_id -> normalisiertes Grundwort
    rechko_path = os.path.join(args.bgospodinov_dir, "resources/db-rechko.sql.gz")
    id_to_key = {}

    with gzip.open(rechko_path, "rt", encoding="utf-8", errors="replace") as f:
        for line in f:
            if not line.startswith("INSERT INTO `word` VALUES "):
                continue
            payload = line[len("INSERT INTO `word` VALUES "):]
            for tup in parse_sql_tuples(payload):
                fields = split_fields(tup)
                if len(fields) >= 2 and fields[0].isdigit():
                    k = norm(fields[1])
                    if k and k in entries:
                        id_to_key[fields[0]] = k

    # 4. db-rechko.sql.gz – Durchlauf 2: derivative_form -> an passende Einträge anhängen
    added_forms = 0
    with gzip.open(rechko_path, "rt", encoding="utf-8", errors="replace") as f:
        for line in f:
            if not line.startswith("INSERT INTO `derivative_form` VALUES "):
                continue
            payload = line[len("INSERT INTO `derivative_form` VALUES "):]
            for tup in parse_sql_tuples(payload):
                fields = split_fields(tup)
                if len(fields) >= 8:
                    form = norm(fields[1])
                    wid = fields[7]
                    key = id_to_key.get(wid)
                    if not form or not key:
                        continue
                    e = entries[key]
                    if form not in e["_forms_set"] and len(e["_forms_set"]) < args.max_forms_per_word:
                        e["_forms_set"].add(form)
                        added_forms += 1

    # 5. Ergebnis schreiben
    os.makedirs(os.path.dirname(args.out), exist_ok=True)
    with open(args.out, "w", encoding="utf-8") as out:
        for key in sorted(entries.keys()):
            e = entries[key]
            forms_sorted = sorted(e.pop("_forms_set"))
            e["derivative_forms"] = forms_sorted
            out.write(json.dumps(e, ensure_ascii=False) + "\n")

    final_lemmas = len(entries)
    final_forms = initial_forms + added_forms

    report = {
        "initial_lemmas": initial_lemmas,
        "initial_forms": initial_forms,
        "rbe_new_lemmas_added": rbe_new_lemmas,
        "rbe_existing_lemmas_enriched": rbe_enriched_existing,
        "rechko_matched_word_ids": len(id_to_key),
        "rechko_new_forms_added": added_forms,
        "final_lemmas": final_lemmas,
        "final_total_forms": final_forms,
    }

    with open(args.report, "w", encoding="utf-8") as rf:
        json.dump(report, rf, ensure_ascii=False, indent=2)

    print(json.dumps(report, ensure_ascii=False, indent=2))

if __name__ == "__main__":
    main()
