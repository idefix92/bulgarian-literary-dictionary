#!/usr/bin/env python3
import argparse
import json
import os
import re
from pathlib import Path
from collections import Counter

CYRILLIC_RE = re.compile(r"[а-яА-ЯёЁ]")

def norm(s: str) -> str:
    if not s:
        return ""
    # Entferne Betonungszeichen (Combining Acute etc.) für den sauberen Abgleich
    s = re.sub(r"[\u0300-\u036f]", "", s)
    return s.strip().lower()

def load_merged_lemmas(path: str):
    lemmas = set()
    with_def = set()
    with open(path, "r", encoding="utf-8") as f:
        for line in f:
            line = line.strip()
            if not line:
                continue
            try:
                obj = json.loads(line)
            except json.JSONDecodeError:
                continue
            word = obj.get("word") or obj.get("lemma") or obj.get("headword") or ""
            key = norm(word)
            if not key:
                continue
            lemmas.add(key)
            has_bg = bool(obj.get("bg_definitions") or obj.get("definitions_bg") or obj.get("definition"))
            has_en = bool(obj.get("en_definitions") or obj.get("definitions_en"))
            if has_bg or has_en:
                with_def.add(key)
    return lemmas, with_def

def inspect_repo(repo_dir: str):
    root = Path(repo_dir)
    files = []
    for p in sorted(root.rglob("*")):
        if ".git" in p.parts:
            continue
        if p.is_file():
            files.append({
                "path": str(p.relative_to(root)),
                "size_bytes": p.stat().st_size,
            })
    return files

def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("--merged", required=True, help="Pfad zu output/merged.jsonl")
    parser.add_argument("--bgospodinov-dir", required=True, help="Pfad zum geklonten bgospodinov Repo")
    parser.add_argument("--out", default="output/bgospodinov_audit.json")
    args = parser.parse_args()

    existing_lemmas, existing_with_def = load_merged_lemmas(args.merged)
    files = inspect_repo(args.bgospodinov_dir)

    report = {
        "existing_merged_lemmas": len(existing_lemmas),
        "existing_merged_with_definitions": len(existing_with_def),
        "bgospodinov_files_count": len(files),
        "bgospodinov_largest_files": sorted(files, key=lambda x: x["size_bytes"], reverse=True)[:20],
        "license_files": [f["path"] for f in files if "license" in f["path"].lower() or "readme" in f["path"].lower()],
        "sample_lines": {},
    }

    # Ziehe Stichproben aus den größten Text-/Daten-Dateien, um die exakte Struktur zu erkennen
    for f_info in report["bgospodinov_largest_files"][:5]:
        rel = f_info["path"]
        ext = Path(rel).suffix.lower()
        if ext in {".json", ".jsonl", ".csv", ".tsv", ".txt", ".xml", ".sql", ".md"}:
            full = Path(args.bgospodinov_dir) / rel
            try:
                with open(full, "r", encoding="utf-8", errors="replace") as fh:
                    report["sample_lines"][rel] = [fh.readline().rstrip("\n") for _ in range(5)]
            except Exception as e:
                report["sample_lines"][rel] = [f"ERROR: {e}"]

    os.makedirs(os.path.dirname(args.out), exist_ok=True)
    with open(args.out, "w", encoding="utf-8") as out:
        json.dump(report, out, ensure_ascii=False, indent=2)

    print(json.dumps(report, ensure_ascii=False, indent=2))

if __name__ == "__main__":
    main()
