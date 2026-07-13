"""
Parses a student-facing booklet docx (e.g. F4_Booklet1_QuestionPaper.docx) into
structured records: {qnum, subject_section, stem, options}. No competency tags
or correct-answer markers are present here — that's exactly what
match_booklet_to_itembank.py recovers by matching stems against the item bank.

Usage:
    python -m scripts.parse_booklet /path/to/Booklet.docx > booklet_parsed.json
"""
import re
import sys
import json
import subprocess
import tempfile
import os

# Update this map if a booklet uses different section header wording.
SECTION_SUBJECT = {
    "Section A --- English": "English",
    "Section B --- Kiswahili": "Kiswahili",
    "Section C --- Mathematics": "Mathematics",
    "Section D --- Social Science": "Social Science",
    "Section E (Optional) --- Biology": "Biology",
    "Section E (Optional) --- Computer Studies": "Computer Studies",
}


def docx_to_markdown(docx_path: str) -> str:
    with tempfile.NamedTemporaryFile(suffix=".md", delete=False) as tmp:
        md_path = tmp.name
    subprocess.run(["pandoc", "-t", "markdown", docx_path, "-o", md_path], check=True)
    text = open(md_path, encoding="utf-8").read()
    os.unlink(md_path)
    return text


def _clean(s: str) -> str:
    s = s.replace("\\[", "[").replace("\\]", "]")
    s = re.sub(r"\*+", "", s)
    s = re.sub(r">", "", s)
    s = re.sub(r"\s+", " ", s).strip()
    return s


# Same issue as the item bank: reading-passage / notice / advertisement blocks
# sometimes sit right after a question's last option, with no numbered item
# in between to act as a natural stop boundary — so without this, that
# following block's text bleeds into the last option captured.
_CONTEXT_BLOCK_MARKER = re.compile(r"\*{2,3}\s*[A-Z][a-zA-Z /]{2,30}:\s*\*{2,3}")
_TRAILING_NOISE_MARKERS = [
    _CONTEXT_BLOCK_MARKER,
    re.compile(r"END OF PAPER", re.IGNORECASE),
    re.compile(r"^#\s", re.MULTILINE),  # a following section header, just in case
]


def _strip_trailing_noise(text: str) -> str:
    earliest = None
    for pattern in _TRAILING_NOISE_MARKERS:
        m = pattern.search(text)
        if m and (earliest is None or m.start() < earliest):
            earliest = m.start()
    return text[:earliest] if earliest is not None else text


def parse_booklet(docx_path: str, booklet_label: str) -> list[dict]:
    text = docx_to_markdown(docx_path)
    section_pattern = re.compile(r"^#\s+(.*)$", re.MULTILINE)
    sections = list(section_pattern.finditer(text))
    questions = []

    for i, sm in enumerate(sections):
        header = sm.group(1).strip()
        if header not in SECTION_SUBJECT:
            continue
        subject = SECTION_SUBJECT[header]
        start = sm.end()
        end = sections[i + 1].start() if i + 1 < len(sections) else len(text)
        chunk = text[start:end]

        item_pattern = re.compile(r"^(\d+)\.\s+(.*?)(?=^\d+\.\s|\Z)", re.DOTALL | re.MULTILINE)
        for im in item_pattern.finditer(chunk):
            qnum, body = im.groups()
            # tolerate both "A.  text" and "> **A.** text" option styles seen across files
            opt_pattern = re.compile(
                r"^\s*>?\s*\*{0,2}([A-D])\.\*{0,2}\s+(.*?)(?=^\s*>?\s*\*{0,2}[A-D]\.\*{0,2}\s|\Z)",
                re.DOTALL | re.MULTILINE,
            )
            opt_matches = list(opt_pattern.finditer(body))
            if not opt_matches:
                continue
            stem = _clean(body[: opt_matches[0].start()])
            options = {om.group(1): _clean(_strip_trailing_noise(om.group(2))) for om in opt_matches}
            questions.append({
                "booklet": booklet_label,
                "qnum": int(qnum),
                "subject_section": subject,
                "stem": stem,
                "options": options,
            })
    return questions


if __name__ == "__main__":
    if len(sys.argv) != 3:
        print("Usage: python -m scripts.parse_booklet <path-to-booklet.docx> <booklet-label>", file=sys.stderr)
        sys.exit(1)
    result = parse_booklet(sys.argv[1], sys.argv[2])
    print(json.dumps(result, indent=2, ensure_ascii=False))
