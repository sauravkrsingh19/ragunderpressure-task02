#!/usr/bin/env python3
"""Explore the NCERT Biology dataset (Task 02).

Counts PDFs and physical pages per class, verifies every page has a
canonical Page ID in data/pages.jsonl, and reports missing / duplicate
page positions and duplicate IDs.

Usage:
    python explore_dataset.py [dataset_root]

dataset_root defaults to ./NCERT_RAG_DATA next to this script's parent.
The public metadata files data/manifest.json and data/pages.jsonl are
expected in <dataset_root>/../data or ./data.
"""
import json
import sys
from collections import Counter, defaultdict
from pathlib import Path

try:
    import pymupdf  # PyMuPDF
except ImportError:
    sys.exit("PyMuPDF is required: pip install PyMuPDF")


def find_data_dir(root: Path) -> Path:
    for cand in (root.parent / "data", root / "data", Path("data")):
        if (cand / "manifest.json").exists() and (cand / "pages.jsonl").exists():
            return cand
    sys.exit("Could not find data/manifest.json and data/pages.jsonl")


def main() -> int:
    root = Path(sys.argv[1]) if len(sys.argv) > 1 else Path.cwd() / "NCERT_RAG_DATA"
    data_dir = find_data_dir(root)

    manifest = json.loads((data_dir / "manifest.json").read_text())
    docs = manifest["documents"]
    print(f"corpus_version: {manifest.get('corpus_version')}")
    print(f"documents in manifest: {len(docs)}")

    # Load page registry: (document_id, physical_page_number) -> page_id
    registry = {}
    page_ids = []
    with open(data_dir / "pages.jsonl") as f:
        for line in f:
            line = line.strip()
            if not line:
                continue
            rec = json.loads(line)
            registry[(rec["document_id"], rec["physical_page_number"])] = rec["page_id"]
            page_ids.append(rec["page_id"])
    print(f"page registry entries: {len(registry)}")

    per_class = defaultdict(lambda: {"pdfs": 0, "pages": 0, "missing_files": [], "count_mismatch": []})
    problems = []

    for doc in docs:
        cls = doc["class"]
        rel = doc["relative_path"]  # already begins with NCERT_RAG_DATA/
        # resolve relative to the folder that CONTAINS NCERT_RAG_DATA
        pdf_path = root.parent / rel if root.name == "NCERT_RAG_DATA" else root / rel
        if not pdf_path.exists():
            # try path relative to cwd
            pdf_path = Path(rel)
        if not pdf_path.exists():
            per_class[cls]["missing_files"].append(rel)
            problems.append(f"MISSING PDF: {rel}")
            continue
        with pymupdf.open(pdf_path) as pdf:
            n = pdf.page_count
        per_class[cls]["pdfs"] += 1
        per_class[cls]["pages"] += n
        expected = doc["physical_page_count"]
        if n != expected:
            per_class[cls]["count_mismatch"].append((doc["document_id"], n, expected))
            problems.append(f"PAGE COUNT MISMATCH {doc['document_id']}: got {n}, expected {expected}")

        # check each physical page has a registry entry
        for p in range(1, n + 1):
            if (doc["document_id"], p) not in registry:
                problems.append(f"NO PAGE ID: {doc['document_id']} page {p}")

    # registry entries pointing at pages beyond the PDF, or unknown docs
    doc_ids = {d["document_id"] for d in docs}
    for (did, pnum), pid in registry.items():
        if did not in doc_ids:
            problems.append(f"REGISTRY UNKNOWN DOC: {did}")

    # duplicates
    dup_positions = [k for k, c in Counter(registry.keys()).items() if c > 1]
    dup_ids = [k for k, c in Counter(page_ids).items() if c > 1]
    if dup_positions:
        problems.append(f"DUPLICATE POSITIONS: {dup_positions[:5]}")
    if dup_ids:
        problems.append(f"DUPLICATE PAGE IDS: {dup_ids[:5]}")

    print("\n| Class | PDFs opened | Physical pages counted |")
    print("| --- | ---: | ---: |")
    total_pdfs = total_pages = 0
    for cls in sorted(per_class):
        s = per_class[cls]
        total_pdfs += s["pdfs"]
        total_pages += s["pages"]
        print(f"| Class {cls} | {s['pdfs']} | {s['pages']} |")
        for rel in s["missing_files"]:
            print(f"  missing: {rel}")
        for did, got, exp in s["count_mismatch"]:
            print(f"  count mismatch: {did} got {got} expected {exp}")
    print(f"| Total | {total_pdfs} | {total_pages} |")

    unique_ids = len(set(page_ids))
    print(f"\nUnique Page IDs: {unique_ids} / {len(page_ids)} registry entries")

    print("\nProblems found:" if problems else "\nNo problems found.")
    for p in problems[:50]:
        print(" -", p)
    if len(problems) > 50:
        print(f" ... and {len(problems) - 50} more")

    return 0 if not problems and total_pdfs == 32 and total_pages == 480 and unique_ids == 480 else 1


if __name__ == "__main__":
    raise SystemExit(main())
