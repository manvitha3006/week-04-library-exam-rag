import json
import math
import re
from pathlib import Path

ROOT = Path(__file__).parent
DATA = ROOT / "data"

STOPWORDS = {
    "what", "is", "the", "a", "an", "if", "i", "to",
    "how", "can", "do", "does", "are", "of", "and",
    "in", "on", "for", "my", "me", "happens", "when"
}

SYNONYMS = {
    "miss": ["misses", "missed", "absence", "absent"],
    "examination": ["exam", "exams"],
    "exam": ["examination", "exams"],
    "library": ["libraries"],
    "hours": ["opening", "timings", "timing"],
    "borrow": ["borrowing", "loan"],
    "register": ["registration"],
}


def load_documents():
    docs = []

    for path in sorted(DATA.glob("*.txt")):
        docs.append({
            "source_id": path.stem,
            "filename": path.name,
            "text": path.read_text(encoding="utf-8")
        })

    handbook_path = DATA / "vector_records.json"

    handbook = json.loads(
        handbook_path.read_text(encoding="utf-8")
    )

    docs.extend(handbook)

    return docs


def tokenize(text):
    words = re.findall(r"[a-z0-9]+", text.lower())

    return [
        word for word in words
        if word not in STOPWORDS
    ]


def expand_query(query):
    words = tokenize(query)
    expanded = set(words)

    for word in words:
        expanded.update(SYNONYMS.get(word, []))

    return expanded


def retrieve(query, records, k=2):
    query_words = expand_query(query)

    if not query_words:
        return []

    document_words = [
        set(tokenize(record["text"]))
        for record in records
    ]

    total_docs = len(records)
    idf = {}

    for word in query_words:
        count = sum(
            1 for words in document_words
            if word in words
        )

        idf[word] = math.log(
            (total_docs + 1) / (count + 1)
        ) + 1

    ranked = []

    for record, words in zip(records, document_words):
        matched = query_words.intersection(words)

        if not matched:
            continue

        score = sum(idf[word] for word in matched)

        score /= math.sqrt(max(len(words), 1))

        ranked.append((score, record))

    ranked.sort(
        key=lambda item: item[0],
        reverse=True
    )

    return [
        {
            "score": round(score, 4),
            **record
        }
        for score, record in ranked[:k]
    ]


def answer(query, grounded=True):

    # Empty query handling
    if not query.strip():
        return (
            "I could not find supporting information "
            "because the query is empty."
        )

    if not grounded:
        return (
            "General answer: Leave approval and "
            "documentation requirements depend on "
            "the institution. Check the official "
            "student handbook or contact the "
            "student support office."
        )

    records = load_documents()

    hits = retrieve(query, records, k=1)

    if not hits:
        return (
            "I could not find supporting information "
            "in the fictional library/examination documents."
        )

    best = hits[0]

    if best["score"] < 0.15:
        return (
            "I could not find sufficiently relevant "
            "information in the available documents."
        )

    source_id = best["source_id"]
    text = best["text"]

    if source_id == "HANDBOOK-001":
        heading = "Handbook-grounded answer:"
    else:
        heading = "Document-grounded answer:"

    return (
        f"{heading}\n\n"
        f"{text}\n\n"
        f"Retrieved source: {source_id}\n"
        f"Relevance score: {best['score']}"
    )


if __name__ == "__main__":

    query = input(
        "Ask the fictional library/exam counselor: "
    )

    print(answer(query))
