#!/usr/bin/env python3
import argparse
import gzip
import json
import os
import re

def norm(s: str) -> str:
    if not s:
        return ""
    s = s.replace("\u00ad", "").replace("`", "")
    s = re.sub(r"[\u0300-\u036f]", "", s)
    return s.strip().lower()

def parse_sql_tuples(values_str: str):
    """Zerlegt MySQL INSERT INTO ... VALUES (...),(...) robust in einzelne Tupel-Strings."""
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
    """Zerlegt ein einzelnes SQL-Tupel in seine Spaltenwerte."""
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
    parser.add_argument("--merged", required=True)
    parser.add_argument("--bgospodinov-dir", required=True)
    parser.add_argument("--out", default="output/bgospodinov_stats.json")
    args = parser.parse_args()

    # 1. Bestehende merged.jsonl laden
    existing_lemmas = set()
    existing_forms = set()
    with open(args.merged, "r", encoding="utf-8") as f:
        for line in f:
            if not line.strip():
                continue
            obj = json.loads(line)
            bw = norm(obj.get("base_word", ""))
            if bw:
                existing_lemmas.add(bw)
            for df in obj.get("derivative_forms", []):
                ndf = norm(df)
                if ndf:
                    existing_forms.add(ndf)

    # 2. db-rechko.sql.gz auswerten (word + derivative_form)
    rechko_path = os.path.join(args.bgospodinov_dir, "resources/db-rechko.sql.gz")
    rechko_id_to_lemma = {}
    rechko_total_forms = 0
    rechko_new_forms_for_existing_lemmas = 0

    with gzip.open(rechko_path, "rt", encoding="utf-8", errors="replace") as f:
        for line in f:
            if line.startswith("INSERT INTO `word` VALUES "):
                payload = line[len("INSERT INTO `word` VALUES "):]
                for tup in parse_sql_tuples(payload):
                    fields = split_fields(tup)
                    if len(fields) >= 2:
                        wid, name = fields[0], fields[1]
                        nname = norm(name)
                        if wid.isdigit() and nname:
                            rechko_id_to_lemma[wid] = nname
            elif line.startswith("INSERT INTO `derivative_form` VALUES "):
                payload = line[len("INSERT INTO `derivative_form` VALUES "):]
                for tup in parse_sql_tuples(payload):
                    fields = split_fields(tup)
                    # (id, name, ..., word_id ist Index 7 laut Stichprobe)
                    if len(fields) >= 8:
                        form_name = norm(fields[1])
                        wid = fields[7]
                        if not form_name:
                            continue
                        rechko_total_forms += 1
                        lemma = rechko_id_to_lemma.get(wid)
                        if lemma and lemma in existing_lemmas and form_name not in existing_forms:
                            rechko_new_forms_for_existing_lemmas += 1

    # 3. db-rbe.sql.gz auswerten (word)
    rbe_path = os.path.join(args.bgospodinov_dir, "resources/db-rbe.sql.gz")
    rbe_total = 0
    rbe_new_lemmas = set()
    rbe_overlap_lemmas = set()

    with gzip.open(rbe_path, "rt", encoding="utf-8", errors="replace") as f:
        for line in f:
            if line.startswith("INSERT INTO `word` VALUES "):
                payload = line[len("INSERT INTO `word` VALUES "):]
                for tup in parse_sql_tuples(payload):
                    fields = split_fields(tup)
                    if len(fields) >= 2:
                        nname = norm(fields[1])
                        if not nname:
                            continue
                        rbe_total += 1
                        if nname in existing_lemmas:
                            rbe_overlap_lemmas.add(nname)
                        else:
                            rbe_new_lemmas.add(nname)

    report = {
        "existing_merged_lemmas": len(existing_lemmas),
        "existing_merged_forms": len(existing_forms),
        "rechko_sql_lemmas": len(rechko_id_to_lemma),
        "rechko_sql_total_derivative_forms": rechko_total_forms,
        "rechko_new_forms_attachable_to_existing_lemmas": rechko_new_forms_for_existing_lemmas,
        "rbe_total_entries": rbe_total,
        "rbe_overlap_with_merged": len(rbe_overlap_lemmas),
        "rbe_truly_new_lemmas_with_definitions": len(rbe_new_lemmas),
    }

    os.makedirs(os.path.dirname(args.out), exist_ok=True)
    with open(args.out, "w", encoding="utf-8") as out:
        json.dump(report, out, ensure_ascii=False, indent=2)
    print(json.dumps(report, ensure_ascii=False, indent=2))

if __name__ == "__main__":
    main()
