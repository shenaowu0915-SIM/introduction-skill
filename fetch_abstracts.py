#!/usr/bin/env python3
"""Fetch abstracts from CrossRef and Semantic Scholar for a list of references.

Reads references from `references_input.json` (a JSON array of {id, authors, title, doi})
and saves results to `abstracts_raw.json`.
"""

import json, time, urllib.request, ssl, re, os

INPUT_FILE = "references_input.json"
OUTPUT_FILE = "abstracts_raw.json"


def load_references(path):
    """Load reference list from JSON file."""
    with open(path, "r", encoding="utf-8") as f:
        data = json.load(f)
    # Support both list and dict formats
    if isinstance(data, list):
        return {str(i + 1): item for i, item in enumerate(data)}
    return data


def fetch_crossref(doi):
    """Fetch abstract from CrossRef API."""
    if not doi:
        return None
    url = f"https://api.crossref.org/works/{doi}"
    try:
        ctx = ssl.create_default_context()
        req = urllib.request.Request(url, headers={"User-Agent": "AbstractFetcher/1.0 (mailto:research@example.com)"})
        with urllib.request.urlopen(req, timeout=15, context=ctx) as resp:
            data = json.loads(resp.read().decode())
            abstract = data.get("message", {}).get("abstract", "")
            if abstract:
                abstract = re.sub(r"<[^>]+>", "", abstract)
                abstract = abstract.replace("&lt;", "<").replace("&gt;", ">").replace("&amp;", "&")
                abstract = " ".join(abstract.split())
            return abstract or None
    except Exception as e:
        print(f"    CrossRef error: {e}")
        return None


def fetch_semantic_scholar(doi):
    """Fetch abstract from Semantic Scholar API."""
    if not doi:
        return None
    url = f"https://api.semanticscholar.org/graph/v1/paper/DOI:{doi}?fields=abstract"
    try:
        ctx = ssl.create_default_context()
        req = urllib.request.Request(url, headers={"User-Agent": "AbstractFetcher/1.0"})
        with urllib.request.urlopen(req, timeout=15, context=ctx) as resp:
            data = json.loads(resp.read().decode())
            abstract = data.get("abstract", "")
            return " ".join(abstract.split()) if abstract else None
    except Exception as e:
        print(f"    Semantic Scholar error: {e}")
        return None


def main():
    if not os.path.exists(INPUT_FILE):
        print(f"ERROR: {INPUT_FILE} not found.")
        print(f"Create it with format: [{{'id': '1', 'authors': '...', 'title': '...', 'doi': '...'}}, ...]")
        return

    refs = load_references(INPUT_FILE)
    print(f"Loaded {len(refs)} references from {INPUT_FILE}")

    results = {}
    for num, ref in refs.items():
        authors = ref.get("authors", "")
        title = ref.get("title", "")
        doi = ref.get("doi", "")
        print(f"[{num}] {title[:80]}...")

        abstract = None
        source = None
        if doi:
            abstract = fetch_crossref(doi)
            source = "CrossRef" if abstract else None
            if not abstract:
                abstract = fetch_semantic_scholar(doi)
                source = "Semantic Scholar" if abstract else "NOT FOUND"
        else:
            source = "NO DOI"

        results[num] = {"authors": authors, "title": title, "doi": doi, "abstract": abstract, "source": source}
        print(f"    -> {'OK' if abstract else 'MISSING'} ({source})")
        time.sleep(0.3)

    with open(OUTPUT_FILE, "w", encoding="utf-8") as f:
        json.dump(results, f, ensure_ascii=False, indent=2)

    found = sum(1 for r in results.values() if r["abstract"])
    print(f"\nDone: {found}/{len(refs)} abstracts fetched → {OUTPUT_FILE}")


if __name__ == "__main__":
    main()
