#!/usr/bin/env python3
import argparse
import gzip
import json
import os
import re

def inspect_sql_gz(path: str, max_inserts_per_table: int = 2):
    tables = []
    inserts = {}
    if not os.path.exists(path):
        return {"error": f"File not found: {path}"}

    with gzip.open(path, "rt", encoding="utf-8", errors="replace") as f:
        for line in f:
            s = line.strip()
            if s.upper().startswith("CREATE TABLE"):
                tables.append(s[:200])
            elif s.upper().startswith("INSERT INTO"):
                m = re.match(r"INSERT INTO\s+[`'\"]?(\w+)[`'\"]?", s, re.IGNORECASE)
                tname = m.group(1) if m else "unknown"
                if tname not in inserts:
                    inserts[tname] = []
                if len(inserts[tname]) < max_inserts_per_table:
                    inserts[tname].append(s[:350])
            if len(tables) >= 30 and all(len(v) >= max_inserts_per_table for v in inserts.values()):
                break

    return {
        "tables_found": len(tables),
        "create_table_previews": tables[:20],
        "insert_samples": inserts,
    }

def inspect_merged_sample(path: str):
    if not os.path.exists(path):
        return {"error": f"File not found: {path}"}
    samples = []
    count = 0
    with open(path, "r", encoding="utf-8") as f:
        for line in f:
            if not line.strip():
                continue
            count += 1
            if len(samples) < 2:
                try:
                    obj = json.loads(line)
                    samples.append({"keys": list(obj.keys()), "preview": str(obj)[:300]})
                except Exception as e:
                    samples.append({"error": str(e)})
    return {"total_lines": count, "samples": samples}

def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("--merged", required=True)
    parser.add_argument("--bgospodinov-dir", required=True)
    parser.add_argument("--out", default="output/bgospodinov_audit.json")
    args = parser.parse_args()

    report = {
        "merged_jsonl": inspect_merged_sample(args.merged),
        "db_rechko": inspect_sql_gz(os.path.join(args.bgospodinov_dir, "resources/db-rechko.sql.gz")),
        "db_rbe": inspect_sql_gz(os.path.join(args.bgospodinov_dir, "resources/db-rbe.sql.gz")),
    }

    os.makedirs(os.path.dirname(args.out), exist_ok=True)
    with open(args.out, "w", encoding="utf-8") as out:
        json.dump(report, out, ensure_ascii=False, indent=2)

    print(json.dumps(report, ensure_ascii=False, indent=2))

if __name__ == "__main__":
    main()
