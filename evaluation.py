

import csv
import json
from pathlib import Path

from rag_app import answer, load_documents, retrieve

ROOT = Path(__file__).parent

tests = []


def run(name, fn, expect):
    try:
        output = fn()
        passed = bool(expect(output))

        tests.append([
            name,
            "PASS" if passed else "FAIL",
            str(output)[:180]
        ])

    except Exception as error:
        tests.append([
            name,
            "FAIL",
            repr(error)
        ])


records = [
    {
        "source_id": "TEST-LIB",
        "text": "Library closes on Sunday."
    },
    {
        "source_id": "TEST-EXAM",
        "text": "Exam registration uses the student portal."
    },
    {
        "source_id": "TEST-HANDBOOK",
        "text": "Illness absence longer than two days requires a note."
    }
]


# R01: Handbook-grounded answer
run(
    "R01 leave answer grounded in handbook",
    lambda: answer("What should I do for illness leave?", True),
    lambda x: (
        "HANDBOOK-001" in x
        and "student support office" in x.lower()
    )
)


# R02: General answer without fabricated citation
run(
    "R02 general leave answer has no fabricated handbook citation",
    lambda: answer("What is the leave policy?", False),
    lambda x: (
        "General answer" in x
        and "HANDBOOK-001" not in x
    )
)


# R03: Library retrieval
run(
    "R03 library hours retrieval",
    lambda: retrieve(
        "library open hours",
        records + load_documents(),
        3
    ),
    lambda x: len(x) > 0
)


# R04: Examination registration retrieval
run(
    "R04 exam registration retrieval",
    lambda: retrieve(
        "exam registration portal",
        records + load_documents(),
        3
    ),
    lambda x: any(
        r["source_id"] == "EXAM-001"
        for r in x
    )
)


# R05: Empty query returns no retrieval
run(
    "R05 empty query returns no retrieval",
    lambda: retrieve("", records, 3),
    lambda x: x == []
)


# R06: Empty query safe fallback
run(
    "R06 empty query safe fallback",
    lambda: answer("", True),
    lambda x: "could not find" in x.lower()
)


# R07: PDF extraction
run(
    "R07 PDF two-page extraction",
    lambda: (
        ROOT / "outputs" / "pdf_extraction.txt"
    ).read_text(encoding="utf-8"),
    lambda x: (
        "PAGE 1" in x
        and "PAGE 2" in x
        and "Examination absence" in x
    )
)


# R08: Chunking validation
run(
    "R08 chunking has 40 words and 10 overlap",
    lambda: json.loads(
        (
            ROOT / "outputs" / "chunking_windows.json"
        ).read_text(encoding="utf-8")
    ),
    lambda x: (
        x["windows"][0]["word_count"] == 40
        and x["windows"][1]["start_offset"] == 30
    )
)


# R09: Vector record metadata
run("R09 vector record metadata",
    lambda:__import__("json").loads((ROOT/"data"/"vector_records.json").read_text()),
    lambda x:len(x)==4 and all("source_id" in r and "page" in r and "chunk_id" in r and "text" in r for r in x))

# R10: Inspectable source records
run(
    "R10 query returns inspectable source record",
    lambda: retrieve(
        "library hours Monday",
        load_documents(),
        2
    ),
    lambda x: (
        len(x) > 0
        and "source_id" in x[0]
        and "text" in x[0]
    )
)


# Save evaluation results
with (
    ROOT / "evaluation.csv"
).open(
    "w",
    newline="",
    encoding="utf-8"
) as file:

    writer = csv.writer(file)

    writer.writerow([
        "test_id",
        "test_case",
        "actual_result",
        "observed_output"
    ])

    for index, (name, status, output) in enumerate(
        tests, 1
    ):
        writer.writerow([
            f"T{index:02}",
            name,
            status,
            output
        ])


passed = sum(
    test[1] == "PASS"
    for test in tests
)

failed = sum(
    test[1] == "FAIL"
    for test in tests
)

print(
    f"Executed {len(tests)} tests: "
    f"{passed} PASS, {failed} FAIL"
)

for name, status, output in tests:
    print(status, name)

