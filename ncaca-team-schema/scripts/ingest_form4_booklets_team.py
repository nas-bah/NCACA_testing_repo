"""
Parses the tagged item bank + the 6 Form Four booklets, matches each booklet
question back to its item-bank competency by stem text, and loads everything
into the TEAM schema (schema_team.sql — booklet_sets / questions / options /
competency), instead of the standalone project's own tables.

Also derives `correct_option` directly: since we know the item bank's correct
answer TEXT, we find which shuffled option letter in the booklet carries that
same text — no need to separately parse the answer-key PDFs for this step
(though cross-checking against them is still a good sanity check; see the
validation note printed at the end).

Usage:
    set DATABASE_URL=postgresql://postgres:pass@localhost:5432/ncaca
    python -m scripts.ingest_form4_booklets_team \
        --booklets-dir "Form 4\\Docs\\Updated" \
        --itembank "Form 4\\Zanzibar_Form4_ItemBank_FINAL.docx" \
        --export-csv form4_team_mapping.csv
"""
import os
import re
import csv
import sys
import argparse
import psycopg2

sys.path.append(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from scripts.parse_itembank import parse_itembank
from scripts.parse_booklet import parse_booklet
from scripts.matching import match_questions, norm, FUZZY_THRESHOLD
from scripts.reference_data import GRADE_ID, SUBJECT_ALIASES
from scripts.seed_reference_team import CYCLE_ID


def find_correct_option_letter(booklet_options: dict, itembank_correct_text: str | None) -> str | None:
    if not itembank_correct_text:
        return None
    target = norm(itembank_correct_text)
    for letter, text in booklet_options.items():
        if norm(text) == target:
            return letter
    return None


def run(booklets_dir: str, itembank_path: str, export_csv: str | None = None):
    conn = psycopg2.connect(os.environ["DATABASE_URL"])
    cur = conn.cursor()

    itembank = parse_itembank(itembank_path)

    booklet_files = sorted(
        f for f in os.listdir(booklets_dir) if re.match(r"F4_Booklet\d+_QuestionPaper\.docx$", f)
    )
    if not booklet_files:
        raise RuntimeError(f"No F4_Booklet*_QuestionPaper.docx files found in {booklets_dir}")

    all_rows = []
    loaded, auto_mapped, flagged = 0, 0, 0
    flagged_rows = []

    for fname in booklet_files:
        label = re.search(r"Booklet(\d+)", fname).group(1)
        parsed = parse_booklet(os.path.join(booklets_dir, fname), label)
        matched = match_questions(parsed, itembank)

        cur.execute(
            "INSERT INTO booklet_sets (booklet_set_id, grade_id, cycle_id) VALUES (%s, %s, %s) "
            "ON CONFLICT (booklet_set_id) DO NOTHING",
            (label, GRADE_ID, CYCLE_ID),
        )

        for r in matched:
            subject = SUBJECT_ALIASES.get(r["subject_section"], r["subject_section"])
            question_id = f"F4-B{label}-Q{r['qnum']:02d}-{subject[:3].upper()}"

            competency_id = None
            correct_option = None
            if r["match"] and r["score"] >= FUZZY_THRESHOLD:
                competency_id = r["match"]["competency"]
                correct_option = find_correct_option_letter(r["options"], r["match"]["correct_text"])
                auto_mapped += 1
            else:
                flagged += 1
                flagged_rows.append({
                    "booklet": label, "qnum": r["qnum"], "subject": r["subject_section"],
                    "score": r["score"], "reason": "no confident item-bank match",
                })

            cur.execute(
                """INSERT INTO questions
                   (question_id, qn_type, question_text, booklet_set_id, competency_id, question_no, correct_option)
                   VALUES (%s, 'AT', %s, %s, %s, %s, %s)
                   ON CONFLICT (question_id) DO NOTHING""",
                (question_id, r["stem"], label, competency_id, r["qnum"], correct_option),
            )
            loaded += 1

            for letter, text in r["options"].items():
                option_id = f"{question_id}-{letter}"
                cur.execute(
                    """INSERT INTO options (option_id, question_id, booklet_set_id, option_text)
                       VALUES (%s, %s, %s, %s) ON CONFLICT (option_id) DO NOTHING""",
                    (option_id, question_id, label, text),
                )

            all_rows.append({
                "booklet": label, "qnum": r["qnum"], "subject": r["subject_section"],
                "question_id": question_id, "competency_id": competency_id,
                "correct_option": correct_option, "confidence": r["score"], "method": r["match_method"],
            })

    conn.commit()
    cur.close()
    conn.close()

    print(f"Booklets processed: {len(booklet_files)}")
    print(f"Questions loaded: {loaded}")
    print(f"Auto-mapped to a competency: {auto_mapped}")
    print(f"Flagged for manual review: {flagged}")
    if flagged_rows:
        print("Flagged rows:")
        for f in flagged_rows:
            print(" ", f)

    missing_correct_option = [r for r in all_rows if r["competency_id"] and not r["correct_option"]]
    if missing_correct_option:
        print(f"\nNote: {len(missing_correct_option)} mapped questions had no matching "
              f"correct-option text in the booklet's own options (worth a manual look):")
        for r in missing_correct_option[:10]:
            print(" ", r["question_id"])

    if export_csv:
        with open(export_csv, "w", newline="", encoding="utf-8") as f:
            writer = csv.DictWriter(f, fieldnames=list(all_rows[0].keys()))
            writer.writeheader()
            writer.writerows(all_rows)
        print(f"\nCSV report written to {export_csv}")


if __name__ == "__main__":
    parser = argparse.ArgumentParser()
    parser.add_argument("--booklets-dir", required=True)
    parser.add_argument("--itembank", required=True)
    parser.add_argument("--export-csv", default=None)
    args = parser.parse_args()
    run(args.booklets_dir, args.itembank, args.export_csv)
