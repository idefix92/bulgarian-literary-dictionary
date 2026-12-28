# Bulgarian Literary Dictionary | Kindle Scribe

Goal: an expanded Bulgarian explanatory dictionary for Kindle Scribe 2024, retaining the Russian language metadata workaround used by yanosh-k/bulgarian_dictionary.

## Status
**Stage 1: data pipeline only.** This repository does not yet produce a Kindle MOBI file. A dictionary-aware MOBI7 compiler and a successful Scribe test are required before publishing an installable release. Do not rename a normal ebook to `.mobi` and expect it to work as a lookup dictionary.

## Build without installing anything
1. In GitHub, upload these files preserving their folder paths.
2. Open **Actions** > **Prepare dictionary data** > **Run workflow**.
3. Download the `dictionary-data` artifact from the completed run.

The workflow downloads the existing Rechko-based JSONL from https://github.com/yanosh-k/bulgarian_dictionary and normalizes entries, definitions and inflected forms. It accepts optional supplemental JSONL files placed under `sources/`, with entries containing `word`/`base_word`, `meaning` or `senses`, and `forms`/`derivative_forms`.

## Important
- Existing source: https://github.com/yanosh-k/bulgarian_dictionary
- The source project's Russian language workaround must be retained in a future OPF/MOBI7 build, but is not yet implemented here.
- Supplemental source licenses must be reviewed before uploading or publishing derived datasets.
- No guarantee that all literary words have a definition: bare word lists do not provide meanings.
