"""
Parses the master, competency-tagged item bank (Zanzibar_Form4_ItemBank_FINAL.docx)
into structured records: {subject, block, strand, competency, stem, options, correct_letter}.

This is the "ground truth" pool that booklet questions are drawn from — booklets
strip the competency tag and shuffle option order, but the question stem and
option text are copied verbatim. That's what makes exact-text matching reliable
in match_booklet_to_itembank.py.

Usage:
    python -m scripts.parse_itembank /path/to/ItemBank.docx > itembank_parsed.json
"""
import re
import sys
import json
import subprocess
import tempfile
import os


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


# Context blocks (reading passages, notices, ads, extracts...) sometimes sit
# right after a question's options, formatted as a bold-italic label like
# "***Advertisement:***" or "***Notice:***". They belong to the SURROUNDING
# text, not to whichever option happens to be captured last — so option
# extraction must stop at the first one of these it sees.
_CONTEXT_BLOCK_MARKER = re.compile(r"\*{2,3}\s*[A-Z][a-zA-Z /]{2,30}:\s*\*{2,3}")
_TRAILING_NOISE_MARKERS = [_CONTEXT_BLOCK_MARKER, re.compile(r"END OF PAPER", re.IGNORECASE)]


def _strip_trailing_noise(text: str) -> str:
    earliest = None
    for pattern in _TRAILING_NOISE_MARKERS:
        m = pattern.search(text)
        if m and (earliest is None or m.start() < earliest):
            earliest = m.start()
    return text[:earliest] if earliest is not None else text


def _parse_options(rest: str):
    marker_pattern = re.compile(r">\s*\*\*([A-D])\b")
    starts = [(m.start(), m.group(1)) for m in marker_pattern.finditer(rest)]
    options, correct_letter = {}, None
    for i, (pos, letter) in enumerate(starts):
        end = starts[i + 1][0] if i + 1 < len(starts) else len(rest)
        chunk = _strip_trailing_noise(rest[pos:end])
        is_correct = "✓" in chunk
        chunk = re.sub(r">\s*\*\*[A-D]\.?\*{0,2}", "", chunk, count=1)
        options[letter] = _clean(chunk.replace("✓", ""))
        if is_correct:
            correct_letter = letter
    return options, correct_letter


def parse_itembank(docx_path: str) -> list[dict]:
    text = docx_to_markdown(docx_path)
    main_text = text.split("Answer Key & Competency Audit")[0]
    anchor_split = main_text.split("Anchor Items")
    pool_text = anchor_split[0]
    anchor_text = anchor_split[1] if len(anchor_split) > 1 else ""

    block_pattern = re.compile(
        r"\*\*Block\s+(\S+)\*\*\s*\*\(([^·]+)·\s*Strand\s*([A-C])\)\*", re.MULTILINE
    )
    matches = list(block_pattern.finditer(pool_text))
    items = []

    for i, m in enumerate(matches):
        block_label, subject, strand = m.group(1).strip(), m.group(2).strip(), m.group(3).strip()
        start = m.end()
        end = matches[i + 1].start() if i + 1 < len(matches) else len(pool_text)
        chunk = pool_text[start:end]

        item_pattern = re.compile(
            r"\*\*(\d+)\.\*\*\s*(.*?)\*\*\\\[([A-Z\-]+\d*)\\\]\*\*(.*?)(?=\*\*\d+\.\*\*|\Z)",
            re.DOTALL,
        )
        for im in item_pattern.finditer(chunk):
            qnum, stem_raw, code, rest = im.groups()
            options, correct_letter = _parse_options(rest)
            items.append({
                "pool_qnum": qnum, "block": block_label, "subject": subject, "strand": strand,
                "competency": code, "stem": _clean(stem_raw), "options": options,
                "correct_letter": correct_letter, "correct_text": options.get(correct_letter),
                "is_anchor": False,
            })

    anchor_item_pattern = re.compile(
        r"\*\*(\d+)\.\*\*\s*\\\[ANCHOR\s*---\s*([^\]]+?)\\?\]\s*(.*?)\*\*\\\[([A-Z\-]+\d*)\\\]\s*\\\[ANCHOR\\\]\*\*(.*?)(?=\*\*\d+\.\*\*|\Z)",
        re.DOTALL,
    )
    for am in anchor_item_pattern.finditer(anchor_text):
        qnum, subject, stem_raw, code, rest = am.groups()
        options, correct_letter = _parse_options(rest)
        items.append({
            "pool_qnum": qnum, "block": None, "subject": subject.rstrip("\\").strip(), "strand": None,
            "competency": code, "stem": _clean(stem_raw), "options": options,
            "correct_letter": correct_letter, "correct_text": options.get(correct_letter),
            "is_anchor": True,
        })
    return items


if __name__ == "__main__":
    if len(sys.argv) != 2:
        print("Usage: python -m scripts.parse_itembank <path-to-itembank.docx>", file=sys.stderr)
        sys.exit(1)
    result = parse_itembank(sys.argv[1])
    print(json.dumps(result, indent=2, ensure_ascii=False))
