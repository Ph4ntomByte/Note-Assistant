"""
evaluate.py — Retrieval Quality Evaluation Script
Note Assistant Thesis Project

Usage:
    1. Start the backend: uvicorn main:app --reload --reload-exclude '.venv'
    2. Upload the 5 dataset notes via the UI or run this script (it uploads automatically)
    3. Run: python evaluate.py

Output:
    results/evaluation_results.csv  — per-question results
    results/evaluation_summary.csv  — aggregated P@1, P@3, P@5, MRR

Note on keyword search:
    Keyword search is evaluated using the most specific term from expected_keywords[0]
    per question (e.g. "ReLU", "Adam", "cosine similarity") rather than the full
    question sentence. Full sentences contain common words like "what", "is", "how"
    that match every note and make keyword search artificially bad.
    This gives keyword search a fair comparison against semantic search.
"""

import json
import requests
import csv
from pathlib import Path

# ── Config ────────────────────────────────────────────────────────────────────
API_BASE  = "http://localhost:8000/api"
DATASET   = Path(__file__).parent / "evaluation_dataset.json"
NOTES_DIR = Path(__file__).parent
RESULTS   = Path(__file__).parent / "results"
USERNAME  = "eval_user"
EMAIL     = "eval@example.com"
PASSWORD  = "evalpassword123"
K_VALUES  = [1, 3, 5]


# ── Auth ──────────────────────────────────────────────────────────────────────

def get_token() -> str:
    r = requests.post(f"{API_BASE}/auth/register",
                      json={"username": USERNAME, "email": EMAIL, "password": PASSWORD})
    if r.status_code == 200:
        print(f"Registered as {USERNAME}")
        return r.json()["access_token"]

    r = requests.post(f"{API_BASE}/auth/login",
                      json={"username": USERNAME, "password": PASSWORD})
    if r.status_code == 200:
        print(f"Logged in as {USERNAME}")
        return r.json()["access_token"]

    raise RuntimeError(f"Auth failed: {r.text}")


def auth_headers(token: str) -> dict:
    return {"Authorization": f"Bearer {token}"}


# ── Upload notes ──────────────────────────────────────────────────────────────

def upload_notes(token: str) -> dict:
    """Upload dataset .md files. Returns {stem: note_id}."""
    note_files = sorted(NOTES_DIR.glob("0*.md"))
    if not note_files:
        raise FileNotFoundError(f"No dataset .md files found in {NOTES_DIR}")

    existing = requests.get(f"{API_BASE}/notes/", headers=auth_headers(token)).json()
    existing_titles = {n["title"] for n in existing}
    stem_to_id = {n["title"]: n["id"] for n in existing}

    for path in note_files:
        stem = path.stem
        if stem in existing_titles:
            print(f"  Already uploaded: {stem}")
            continue
        with open(path, "rb") as f:
            r = requests.post(
                f"{API_BASE}/notes/upload",
                headers=auth_headers(token),
                files={"files": (path.name, f, "text/markdown")},
                data={"tags": '["evaluation"]'}
            )
        if r.status_code == 200:
            note_id = r.json()[0]["id"]
            stem_to_id[stem] = note_id
            print(f"  Uploaded: {stem} → {note_id}")
        else:
            print(f"  FAILED: {stem}: {r.text}")

    # refresh
    all_notes = requests.get(f"{API_BASE}/notes/", headers=auth_headers(token)).json()
    return {n["title"]: n["id"] for n in all_notes}


# ── Search ────────────────────────────────────────────────────────────────────

def semantic_search(query: str, k: int, token: str) -> list:
    r = requests.get(
        f"{API_BASE}/notes/search/semantic/{requests.utils.quote(query)}",
        headers=auth_headers(token),
        params={"k": k}
    )
    if r.status_code != 200:
        return []
    data = r.json()
    results = data if isinstance(data, list) else data.get("results", [])
    return [res["title"] for res in results]


def keyword_search(keyword: str, token: str) -> list:
    """Search using a specific keyword term, not the full question sentence."""
    r = requests.get(
        f"{API_BASE}/notes/search/keyword/{requests.utils.quote(keyword)}",
        headers=auth_headers(token),
    )
    if r.status_code != 200:
        return []
    data = r.json()
    results = data if isinstance(data, list) else data.get("results", [])
    return [res["title"] for res in results]


# ── Metrics ───────────────────────────────────────────────────────────────────

def precision_at_k(retrieved: list, relevant: str, k: int) -> float:
    return 1.0 if relevant in retrieved[:k] else 0.0


def reciprocal_rank(retrieved: list, relevant: str) -> float:
    for i, title in enumerate(retrieved, 1):
        if title == relevant:
            return 1.0 / i
    return 0.0


# ── Main ──────────────────────────────────────────────────────────────────────

def evaluate():
    RESULTS.mkdir(exist_ok=True)

    print("Authenticating...")
    token = get_token()

    print("Uploading dataset notes...")
    upload_notes(token)

    with open(DATASET) as f:
        questions = json.load(f)

    per_question_rows = []
    semantic_scores = {k: [] for k in K_VALUES}
    keyword_scores  = {k: [] for k in K_VALUES}
    semantic_mrr, keyword_mrr = [], []

    print(f"\nEvaluating {len(questions)} questions...\n")

    for q in questions:
        qid        = q["id"]
        question   = q["question"]
        relevant   = q["source_note"]
        difficulty = q["difficulty"]
        # Use the first (most specific) expected keyword for keyword search
        kw_query   = q["expected_keywords"][0]

        sem_results = semantic_search(question, k=5, token=token)
        kw_results  = keyword_search(kw_query, token=token)

        sem_p  = {k: precision_at_k(sem_results, relevant, k) for k in K_VALUES}
        kw_p   = {k: precision_at_k(kw_results,  relevant, k) for k in K_VALUES}
        sem_rr = reciprocal_rank(sem_results, relevant)
        kw_rr  = reciprocal_rank(kw_results,  relevant)

        for k in K_VALUES:
            semantic_scores[k].append(sem_p[k])
            keyword_scores[k].append(kw_p[k])
        semantic_mrr.append(sem_rr)
        keyword_mrr.append(kw_rr)

        row = {
            "id":           qid,
            "question":     question,
            "kw_query":     kw_query,
            "source_note":  relevant,
            "difficulty":   difficulty,
            "sem_p@1":      sem_p[1],
            "sem_p@3":      sem_p[3],
            "sem_p@5":      sem_p[5],
            "sem_mrr":      round(sem_rr, 4),
            "sem_top1":     sem_results[0] if sem_results else "",
            "kw_p@1":       kw_p[1],
            "kw_p@3":       kw_p[3],
            "kw_p@5":       kw_p[5],
            "kw_mrr":       round(kw_rr, 4),
            "kw_top1":      kw_results[0] if kw_results else "",
        }
        per_question_rows.append(row)

        sem_hit = "HIT " if sem_p[1] else "MISS"
        kw_hit  = "HIT " if kw_p[1]  else "MISS"
        print(f"  Q{qid:02d} [{difficulty:6s}]  "
              f"Sem P@1={sem_p[1]:.0f} ({sem_hit})  "
              f"KW P@1={kw_p[1]:.0f} ({kw_hit})  "
              f"kw_query={repr(kw_query)}")

    # ── Per-question CSV ──────────────────────────────────────────────────────
    per_q_path = RESULTS / "evaluation_results.csv"
    with open(per_q_path, "w", newline="") as f:
        w = csv.DictWriter(f, fieldnames=list(per_question_rows[0].keys()))
        w.writeheader()
        w.writerows(per_question_rows)
    print(f"\nPer-question results → {per_q_path}")

    # ── Summary CSV ───────────────────────────────────────────────────────────
    n = len(questions)
    summary_rows = []
    for k in K_VALUES:
        summary_rows.append({
            "metric":   f"P@{k}",
            "semantic": round(sum(semantic_scores[k]) / n, 4),
            "keyword":  round(sum(keyword_scores[k])  / n, 4),
        })
    summary_rows.append({
        "metric":   "MRR",
        "semantic": round(sum(semantic_mrr) / n, 4),
        "keyword":  round(sum(keyword_mrr)  / n, 4),
    })

    summary_path = RESULTS / "evaluation_summary.csv"
    with open(summary_path, "w", newline="") as f:
        w = csv.DictWriter(f, fieldnames=["metric", "semantic", "keyword"])
        w.writeheader()
        w.writerows(summary_rows)
    print(f"Summary           → {summary_path}")

    # ── Print table ───────────────────────────────────────────────────────────
    print("\n" + "="*52)
    print(f"{'Metric':<8}  {'Semantic':>10}  {'Keyword':>10}  {'Winner'}")
    print("-"*52)
    for row in summary_rows:
        s, kw = row["semantic"], row["keyword"]
        winner = "Semantic" if s > kw else ("Keyword" if kw > s else "Tie")
        print(f"{row['metric']:<8}  {s:>10.4f}  {kw:>10.4f}  {winner}")
    print("="*52)

    print(f"\nTotal questions: {n}")
    print("\nBreakdown by difficulty (Semantic P@1):")
    for diff in ["easy", "medium"]:
        subset = [r for r in per_question_rows if r["difficulty"] == diff]
        if subset:
            avg = sum(r["sem_p@1"] for r in subset) / len(subset)
            print(f"  {diff:6s}: {avg:.4f}  ({len(subset)} questions)")

    print("\nKeyword MISS breakdown (P@1=0):")
    misses = [r for r in per_question_rows if r["kw_p@1"] == 0]
    for r in misses:
        print(f"  Q{r['id']:02d}: query={repr(r['kw_query'])}  "
              f"top1={repr(r['kw_top1'])}  expected={repr(r['source_note'])}")


if __name__ == "__main__":
    evaluate()