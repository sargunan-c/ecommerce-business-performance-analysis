"""
Phase 2: Execute SQL Business Analysis & KPI Reconciliation against SQLite DB.
Exports query outputs to data/processed/sql_q*.csv and docs/sql_results.md.
"""
from pathlib import Path
import re
import sqlite3
import pandas as pd

BASE_DIR = Path(__file__).resolve().parent.parent
DB_PATH = BASE_DIR / "data" / "processed" / "olist_ecommerce.db"
SQL_FILE = BASE_DIR / "sql" / "01_business_questions.sql"
KPI_SQL_FILE = BASE_DIR / "sql" / "02_kpi_reconciliation.sql"
PROCESSED_DIR = BASE_DIR / "data" / "processed"
DOCS_DIR = BASE_DIR / "docs"


def split_sql_queries(sql_text: str):
    # Split on "-- Q<num>:" headers
    pattern = re.compile(r"(?=^-- Q\d+:)", re.MULTILINE)
    parts = [p.strip() for p in pattern.split(sql_text) if p.strip() and "-- Q" in p]
    queries = []
    for part in parts:
        lines = part.splitlines()
        title = lines[0].lstrip("- ").strip()
        # Remove comment lines at top for clean execution
        sql_body = "\n".join(lines)
        queries.append((title, sql_body))
    return queries


def df_to_md(df: pd.DataFrame) -> str:
    cols = list(df.columns)
    header = "| " + " | ".join(cols) + " |"
    sep = "| " + " | ".join(["---"] * len(cols)) + " |"
    rows = []
    for row in df.itertuples(index=False, name=None):
        rows.append("| " + " | ".join(str(v) for v in row) + " |")
    return "\n".join([header, sep] + rows)


def main():
    sql_text = SQL_FILE.read_text(encoding="utf-8")
    queries = split_sql_queries(sql_text)
    kpi_sql = KPI_SQL_FILE.read_text(encoding="utf-8")

    md_lines = [
        "# SQL Business Analysis Results (Olist E-Commerce)",
        "",
        "All queries executed directly against `data/processed/olist_ecommerce.db` (SQLite).",
        "",
    ]

    with sqlite3.connect(DB_PATH) as conn:
        # Run KPI Reconciliation
        kpi_df = pd.read_sql_query(kpi_sql, conn)
        kpi_df.to_csv(PROCESSED_DIR / "sql_kpi_summary.csv", index=False)
        print("=== EXECUTIVE KPI SUMMARY ===")
        print(kpi_df.to_string(index=False))
        md_lines.append("## Executive KPI Summary")
        md_lines.append("")
        md_lines.append(df_to_md(kpi_df))
        md_lines.append("")

        # Run Q1..Q10
        for idx, (title, q_sql) in enumerate(queries, start=1):
            print(f"\nRunning {title}...", flush=True)
            df = pd.read_sql_query(q_sql, conn)
            out_csv = PROCESSED_DIR / f"sql_q{idx:02d}.csv"
            df.to_csv(out_csv, index=False)
            print(f"=== {title} ({len(df)} rows) ===", flush=True)
            print(df.to_string(index=False), flush=True)
            md_lines.append(f"## {title}")
            md_lines.append("")
            md_lines.append(df_to_md(df))
            md_lines.append("")

    (DOCS_DIR / "sql_results.md").write_text("\n".join(md_lines), encoding="utf-8")
    print(f"\nSaved markdown report to {DOCS_DIR / 'sql_results.md'}")


if __name__ == "__main__":
    main()
