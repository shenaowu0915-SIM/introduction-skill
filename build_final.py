#!/usr/bin/env python3
"""
Build final abstract collection from multiple sources:
  Zotero DB → PDF extraction (PyPDF2) → abstracts_raw.json
Reads references from `references_input.json`, merges all sources,
outputs `abstracts_final.json` and `参考文献摘要汇总.md`.
"""

import sqlite3, json, os, re

INPUT_FILE = "references_input.json"
ZOTERO_DB = "zotero_copy.sqlite"
RAW_JSON = "abstracts_raw.json"
OUTPUT_JSON = "abstracts_final.json"
OUTPUT_MD = "参考文献摘要汇总.md"


def load_references(path):
    with open(path, "r", encoding="utf-8") as f:
        data = json.load(f)
    if isinstance(data, list):
        return {str(i + 1): item for i, item in enumerate(data)}
    return data


def load_zotero(db_path):
    """Extract abstracts from Zotero SQLite database."""
    if not os.path.exists(db_path):
        print(f"Zotero DB not found: {db_path}")
        return {}
    db = sqlite3.connect(db_path)
    rows = db.execute("""
        SELECT iv_doi.value, iv_abs.value, iv_title.value
        FROM items i
        JOIN itemTypes it ON i.itemTypeID = it.itemTypeID
        LEFT JOIN itemData id_doi ON i.itemID = id_doi.itemID AND id_doi.fieldID = 8
        LEFT JOIN itemDataValues iv_doi ON id_doi.valueID = iv_doi.valueID
        LEFT JOIN itemData id_abs ON i.itemID = id_abs.itemID AND id_abs.fieldID = 2
        LEFT JOIN itemDataValues iv_abs ON id_abs.valueID = iv_abs.valueID
        LEFT JOIN itemData id_title ON i.itemID = id_title.itemID AND id_title.fieldID = 1
        LEFT JOIN itemDataValues iv_title ON id_title.valueID = iv_title.valueID
        WHERE iv_doi.value IS NOT NULL AND iv_doi.value != ''
    """).fetchall()
    db.close()

    lookup = {}
    for doi, abstract, title in rows:
        if abstract:
            lookup[doi.strip().lower()] = " ".join(abstract.strip().split())
    print(f"Zotero: {len(lookup)} items with abstracts")
    return lookup


def extract_from_pdf(pdf_path):
    """Try to extract abstract from a PDF file using PyPDF2."""
    try:
        import PyPDF2
        with open(pdf_path, "rb") as f:
            reader = PyPDF2.PdfReader(f)
            text = ""
            for pn in range(min(3, len(reader.pages))):
                text += (reader.pages[pn].extract_text() or "") + "\n"
            m = re.search(r"(?:Abstract|A B S T R A C T)[:\s-]*\n?(.+?)(?:\n\n|\n(?:\d\.|[A-Z][a-z]+\s))",
                          text, re.DOTALL)
            if m:
                abstract = " ".join(m.group(1).split())
                if len(abstract) > 100:
                    return abstract
    except Exception:
        pass
    return None


def main():
    if not os.path.exists(INPUT_FILE):
        print(f"ERROR: {INPUT_FILE} not found.")
        return

    refs = load_references(INPUT_FILE)
    print(f"References: {len(refs)} from {INPUT_FILE}")

    # Source 1: Zotero
    zotero = load_zotero(ZOTERO_DB)

    # Source 2: Previously fetched online abstracts
    online = {}
    if os.path.exists(RAW_JSON):
        with open(RAW_JSON, "r", encoding="utf-8") as f:
            online = json.load(f)

    # Source 3: PDF files in working directory
    pdf_dir = os.path.dirname(os.path.abspath(__file__))
    pdf_files = [f for f in os.listdir(pdf_dir) if f.lower().endswith(".pdf")]

    results = {}
    for num, ref in refs.items():
        authors = ref.get("authors", "")
        title = ref.get("title", "")
        doi = ref.get("doi", "")
        abstract = None
        source = None

        # Priority: Zotero > Online API > PDF
        if doi and doi.lower() in zotero:
            abstract = zotero[doi.lower()]
            source = "Zotero"

        if not abstract and num in online and online[num].get("abstract"):
            abstract = online[num]["abstract"]
            source = online[num].get("source", "Online API")

        if not abstract:
            # Try matching PDF by filename keyword (first significant word of title)
            for pdf_file in pdf_files:
                keywords = title.lower().split()[:3]
                if any(kw.lower() in pdf_file.lower() for kw in keywords if len(kw) > 4):
                    pdf_path = os.path.join(pdf_dir, pdf_file)
                    abstract = extract_from_pdf(pdf_path)
                    if abstract:
                        source = "PDF extraction"
                        break

        results[num] = {
            "authors": authors,
            "title": title,
            "doi": doi,
            "abstract": abstract,
            "source": source if abstract else "NOT FOUND",
        }
        print(f"[{num:2d}] {'OK' if abstract else 'MISSING':7s} ({results[num]['source']:20s}): {title[:65]}...")

    # Save JSON
    with open(OUTPUT_JSON, "w", encoding="utf-8") as f:
        json.dump(results, f, ensure_ascii=False, indent=2)

    # Generate Markdown
    found = sum(1 for r in results.values() if r["abstract"])
    lines = [
        "# 参考文献摘要汇总（按引言引用顺序）",
        "",
        f"**共 {len(refs)} 篇参考文献** | 已获取摘要: {found} 篇 | 未获取: {len(refs) - found} 篇",
        "",
        "---",
        "",
    ]
    for num, ref in refs.items():
        r = results[num]
        lines.append(f"## [{num}] {r['title']}")
        lines.append(f"**作者**: {r['authors']}")
        if r["doi"]:
            lines.append(f"**DOI**: [{r['doi']}](https://doi.org/{r['doi']})")
        lines.append(f"**数据来源**: {r['source']}")
        lines.append("")
        lines.append(r["abstract"] if r["abstract"] else "*摘要未能获取，请手动补充。*")
        lines.append("")
        lines.append("---")
        lines.append("")

    with open(OUTPUT_MD, "w", encoding="utf-8") as f:
        f.write("\n".join(lines))

    print(f"\nDone: {found}/{len(refs)} abstracts → {OUTPUT_JSON}, {OUTPUT_MD}")


if __name__ == "__main__":
    main()
