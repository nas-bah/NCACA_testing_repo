"""
Seeds the reference tables (grade, cycle, competency) in the team's NCACA
schema for Form Four. Run this once before ingest_form4_booklets_team.py.

Usage:
    set DATABASE_URL=postgresql://postgres:pass@localhost:5432/ncaca
    python -m scripts.seed_reference_team
"""
import os
import sys
import psycopg2

sys.path.append(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from scripts.reference_data import GRADE_ID, GRADE_NAME, COMPETENCIES

CYCLE_ID = "form4-pilot-2026"
CYCLE_NAME = "Form Four Pilot Assessment 2026"


def run():
    conn = psycopg2.connect(os.environ["DATABASE_URL"])
    cur = conn.cursor()

    cur.execute(
        "INSERT INTO grade (grade_id, grade_name) VALUES (%s, %s) "
        "ON CONFLICT (grade_id) DO NOTHING",
        (GRADE_ID, GRADE_NAME),
    )

    cur.execute(
        "INSERT INTO cycle (cycle_id, cycle_name, description) VALUES (%s, %s, %s) "
        "ON CONFLICT (cycle_id) DO NOTHING",
        (CYCLE_ID, CYCLE_NAME, "Pilot cycle used to load Form Four mock booklets and item bank"),
    )

    inserted = 0
    for subject, competency_id, description in COMPETENCIES:
        cur.execute(
            "INSERT INTO competency (competency_id, grade_id, subject, description) "
            "VALUES (%s, %s, %s, %s) ON CONFLICT (competency_id) DO NOTHING",
            (competency_id, GRADE_ID, subject, description),
        )
        inserted += cur.rowcount

    conn.commit()
    print(f"Grade '{GRADE_ID}' and cycle '{CYCLE_ID}' seeded.")
    print(f"Competencies inserted: {inserted} (already-existing ones skipped)")
    cur.close()
    conn.close()


if __name__ == "__main__":
    run()
