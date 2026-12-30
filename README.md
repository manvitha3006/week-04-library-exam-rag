# Week 04 – Fictional Library & Examination FAQ with RAG

## Overview
A small, reproducible Q&A and retrieval practical using synthetic fictional documents. It compares an ungrounded general leave-policy answer with an answer grounded in a fictional student handbook. Retrieval uses a local bag-of-words cosine similarity baseline (no paid API or external dataset).

## Run
```bash
python -m pip install -r requirements.txt
python pdf_check.py
python chunking.py
python evaluation.py
python rag_app.py
```

## Data and manifest
`data/` contains four short TXT FAQs, a two-page synthetic handbook PDF, a JSON manifest, and three vector-record examples. The manifest records filename, source ID, publication date, allowed audience and extraction status.

## RAG architecture and stored data
**Ingestion path:** TXT/PDF files → text extraction → metadata attachment (source ID, filename, page, audience, publication date) → 40-word chunks with 10-word overlap (demonstrated separately) → token-count vectors → `data/vector_records.json` (three example records).
**Query path:** user question → tokenization/vectorization → cosine similarity against stored chunk vectors (the runnable baseline computes vectors at query time) → top matching text + source metadata → grounded answer.

The data stored between ingestion and query paths is the chunk text, source ID, page, and (in a production vector DB) its embedding vector. This lab stores three inspectable chunk records as JSON and computes a lightweight lexical vector for retrieval at runtime; it does not claim to use a neural embedding model or an external vector database.

## General vs grounded leave answer
General response: "Leave approval and documentation requirements depend on the institution. Check the official student handbook or contact the student support office."
Grounded response uses the handbook excerpt: for illness lasting more than two consecutive teaching days, submit a note to the student support office. The grounded response includes source ID `HANDBOOK-001`.

## PDF extraction inspection
The included PDF is a synthetic two-page PDF created for this exercise. `pdf_check.py` extracts both pages. `outputs/pdf_extraction.txt` records the extracted text. Visual comparison against the authored source lines: headings and policy sentences are present; no missing or malformed text was observed in this generated sample. For a scanned/complex external PDF, OCR and manual visual verification would be needed.

## Chunking
A 100-token synthetic text is split into 40-word windows with 10-word overlap. Start offsets are 0, 30, 60. The sentence "Students should submit the request before the deadline." is positioned across the first-window boundary in the saved demonstration text, illustrating why overlap retains context. (Offsets are zero-based word offsets.)

## Vector records
`data/vector_records.json` contains three chunks with `chunk_id`, `source_id`, `page`, and text. `rag_app.retrieve()` returns similarity score plus original record metadata so the query result can be inspected.

## Evaluation
Run `python evaluation.py` to generate `evaluation.csv` with actual observed test outcomes. Tests cover grounded/general answers, retrieval, empty input, PDF extraction, chunk overlap, metadata, and query record inspection. Do not edit the results to force a pass.

## Key observations
1. Grounding gives a traceable answer and source, while a general answer cannot assert the institution's exact policy.
2. Chunk overlap helps retain a sentence that crosses a chunk boundary.
3. This is an educational lexical retrieval baseline, not a production semantic embedding model. A neural embedding service/vector database can replace the local vectorizer later.
