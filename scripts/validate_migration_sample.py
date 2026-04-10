#!/usr/bin/env python3
"""
Spot-check migrated rows against arcface_pytorch_main/face_embedding_data/user.txt.

Compares cosine(face_db, face_legacy) for a sample of usernames present in both.
Voice side can be extended similarly if legacy npy均值 is reproduced in DB.

  pip install -r scripts/requirements-migrate.txt
  python scripts/validate_migration_sample.py --mysql-user bioaccess --mysql-password bioaccess --sample 10
"""

from __future__ import annotations

import argparse
import ast
import json
import random
import sys
from pathlib import Path
from typing import Dict, List


def parse_user_txt(path: Path) -> Dict[str, List[float]]:
    out: Dict[str, List[float]] = {}
    if not path.is_file():
        return out
    with path.open(encoding="utf-8", errors="replace") as f:
        for raw in f:
            line = raw.strip()
            if not line or ":" not in line:
                continue
            name, rest = line.split(":", 1)
            try:
                vec = ast.literal_eval(rest.strip())
            except (SyntaxError, ValueError):
                continue
            if isinstance(vec, list) and vec:
                out[name.strip()] = [float(x) for x in vec]
    return out


def cosine(a: List[float], b: List[float]) -> float:
    import numpy as np

    x = np.asarray(a, dtype=np.float64)
    y = np.asarray(b, dtype=np.float64)
    denom = float(np.linalg.norm(x) * np.linalg.norm(y)) + 1e-12
    return float(np.dot(x, y) / denom)


def main() -> int:
    ap = argparse.ArgumentParser()
    ap.add_argument("--repo-root", type=Path, default=Path(__file__).resolve().parents[1])
    ap.add_argument("--mysql-host", default="localhost")
    ap.add_argument("--mysql-port", type=int, default=3306)
    ap.add_argument("--mysql-user", required=True)
    ap.add_argument("--mysql-password", default="")
    ap.add_argument("--mysql-database", default="bioaccess")
    ap.add_argument("--sample", type=int, default=10)
    ap.add_argument("--min-cosine", type=float, default=0.999)
    args = ap.parse_args()

    try:
        import pymysql
    except ImportError:
        print("pip install pymysql", file=sys.stderr)
        return 1

    legacy = parse_user_txt(
        args.repo_root / "arcface_pytorch_main" / "face_embedding_data" / "user.txt"
    )
    if not legacy:
        print("No legacy user.txt", file=sys.stderr)
        return 1

    conn = pymysql.connect(
        host=args.mysql_host,
        port=args.mysql_port,
        user=args.mysql_user,
        password=args.mysql_password,
        database=args.mysql_database,
        charset="utf8mb4",
        cursorclass=pymysql.cursors.DictCursor,
    )
    try:
        with conn.cursor() as cur:
            cur.execute("SELECT username, face_embedding FROM users WHERE face_embedding IS NOT NULL")
            rows = cur.fetchall()
    finally:
        conn.close()

    by_user = {r["username"]: r["face_embedding"] for r in rows}
    common = [u for u in by_user if u in legacy]
    if not common:
        print("No overlapping usernames between DB and user.txt", file=sys.stderr)
        return 1

    random.shuffle(common)
    pick = common[: args.sample]
    worst = 1.0
    for u in pick:
        db_vec = by_user[u]
        if isinstance(db_vec, str):
            db_vec = json.loads(db_vec)
        leg = legacy[u]
        c = cosine(db_vec, leg)
        worst = min(worst, c)
        print(f"{u}: cosine(face) = {c:.6f}")

    if worst < args.min_cosine:
        print(
            f"FAIL: worst cosine {worst} < threshold {args.min_cosine}",
            file=sys.stderr,
        )
        return 2
    print("OK")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
