# Task 02 - Explore the NCERT Biology Dataset

Python script that explores the ncert-bio-v1 NCERT Biology dataset: counts PDFs and physical pages per class, verifies every physical page has a canonical Page ID, and reports missing files, page-count mismatches, missing/duplicate page positions and duplicate IDs.

## Requirements

- Python 3.12+
- pip install PyMuPDF==1.28.2

## Layout

    project/
    ├── explore_dataset.py      <- this script
    ├── data/
    │   ├── manifest.json       <- from opencodeiiita/RAGUnderPressure repo
    │   └── pages.jsonl         <- from opencodeiiita/RAGUnderPressure repo
    └── NCERT_RAG_DATA/         <- downloaded from the Google Drive link in data/README.md
        ├── manifest.json
        ├── Class_11/Biology/*.pdf
        └── Class_12/Biology/*.pdf

## Run

    pip install PyMuPDF==1.28.2
    python explore_dataset.py /path/to/NCERT_RAG_DATA

The script exits 0 only when all 32 PDFs / 480 pages / 480 unique Page IDs check out.
