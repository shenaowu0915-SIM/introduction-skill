#!/usr/bin/env python3
"""Update abstracts_raw.json with manually extracted PDF abstracts.

Reads manual abstracts from `pdf_abstracts_manual.json` (a dict of {ref_id: abstract_text})
and merges them into abstracts_raw.json for entries where abstract is missing.
"""

import json, os

RAW_JSON = "abstracts_raw.json"
MANUAL_JSON = "pdf_abstracts_manual.json"


def main():
    if not os.path.exists(RAW_JSON):
        print(f"ERROR: {RAW_JSON} not found. Run fetch_abstracts.py first.")
        return

    with open(RAW_JSON, "r", encoding="utf-8") as f:
        results = json.load(f)

    if os.path.exists(MANUAL_JSON):
        with open(MANUAL_JSON, "r", encoding="utf-8") as f:
            manual = json.load(f)
        for k, v in manual.items():
            if not results[k]["abstract"]:
                results[k]["abstract"] = v
                results[k]["source"] = "PDF extraction"
        added = sum(1 for k in manual if k in results)
        print(f"Added {added} manual PDF abstracts from {MANUAL_JSON}")
    else:
        print(f"Note: {MANUAL_JSON} not found — create it to add manual PDF abstracts.")
        print(f'Format: {{"ref_id": "abstract text", ...}}')

    with open(RAW_JSON, "w", encoding="utf-8") as f:
        json.dump(results, f, ensure_ascii=False, indent=2)

    found = sum(1 for r in results.values() if r["abstract"])
    missing = [k for k, v in results.items() if not v["abstract"]]
    print(f"Status: {found}/{len(results)} abstracts")
    if missing:
        print(f"Still missing: {sorted(missing, key=int)}")


if __name__ == "__main__":
    main()
