#!/usr/bin/env python3
"""
Import legacy embeddings into MySQL `users` for the Java stack.

Sources (under repo root):
  - arcface_pytorch_main/face_embedding_data/user.txt  — lines: username: [float, ...]
  - VoiceprintRecognition/audio_db/<username>/*.npy   — mean-pooled to one voice vector

Optional:
  - database/ — reserved hook for future SQLite/JSON exports (currently scanned only).

Requires: pip install -r scripts/requirements-migrate.txt

Example:
  set BIOACCESS_ROOT=D:\\app\\IdeaProjects\\bioAccess
  python scripts/migrate_legacy_data.py --mysql-host localhost --mysql-user bioaccess --mysql-password bioaccess --mysql-database bioaccess
"""

from __future__ import annotations

import argparse
import ast
import json
import sys
from pathlib import Path
from typing import Any, Dict, List, Optional, Tuple


def repo_root(cli: Path) -> Path:
    return cli.resolve()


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
            name = name.strip()
            rest = rest.strip()
            try:
                vec = ast.literal_eval(rest)
            except (SyntaxError, ValueError):
                continue
            if isinstance(vec, list) and vec:
                try:
                    out[name] = [float(x) for x in vec]
                except (TypeError, ValueError):
                    continue
    return out


def voice_vectors_from_audio_db(audio_db: Path) -> Dict[str, List[float]]:
    try:
        import numpy as np
    except ImportError:
        print("numpy required for audio_db import", file=sys.stderr)
        return {}

    out: Dict[str, List[float]] = {}
    if not audio_db.is_dir():
        return out
    for user_dir in sorted(audio_db.iterdir()):
        if not user_dir.is_dir():
            continue
        arrs: List[Any] = []
        for npy in sorted(user_dir.glob("*.npy")):
            arrs.append(np.load(npy))
        if not arrs:
            continue
        stacked = np.stack(arrs, axis=0)
        v = stacked.mean(axis=0)
        out[user_dir.name] = v.astype(float).tolist()
    return out


def scan_database_dir(database_dir: Path) -> None:
    """Hook: extend with SQLite/CSV importers when legacy `database/` layout is known."""
    if not database_dir.is_dir():
        return
    entries = list(database_dir.iterdir())
    if entries:
        print(f"Note: {database_dir} has {len(entries)} entries; no automatic importer yet.")


def connect_mysql(args: argparse.Namespace):
    import pymysql

    return pymysql.connect(
        host=args.mysql_host,
        port=args.mysql_port,
        user=args.mysql_user,
        password=args.mysql_password,
        database=args.mysql_database,
        charset="utf8mb4",
        cursorclass=pymysql.cursors.DictCursor,
    )


def main() -> int:
    ap = argparse.ArgumentParser(description="Migrate legacy face/voice embeddings to MySQL.")
    ap.add_argument(
        "--repo-root",
        type=Path,
        default=Path(__file__).resolve().parents[1],
        help="Repository root (default: parent of scripts/)",
    )
    ap.add_argument("--mysql-host", default="localhost")
    ap.add_argument("--mysql-port", type=int, default=3306)
    ap.add_argument("--mysql-user", required=True)
    ap.add_argument("--mysql-password", default="")
    ap.add_argument("--mysql-database", default="bioaccess")
    ap.add_argument(
        "--allow-partial",
        action="store_true",
        help="Insert rows with only face or only voice (missing side stored as NULL)",
    )
    ap.add_argument(
        "--skip-existing",
        action="store_true",
        help="Skip usernames that already exist in users table",
    )
    ap.add_argument("--dry-run", action="store_true")
    args = ap.parse_args()

    root = repo_root(args.repo_root)
    face_path = root / "arcface_pytorch_main" / "face_embedding_data" / "user.txt"
    audio_db = root / "VoiceprintRecognition" / "audio_db"
    database_dir = root / "database"

    face_map = parse_user_txt(face_path)
    voice_map = voice_vectors_from_audio_db(audio_db)
    scan_database_dir(database_dir)

    usernames = set(face_map) | set(voice_map)
    if not usernames:
        print("No data found. Check paths:", face_path, audio_db, file=sys.stderr)
        return 1

    to_insert: List[Tuple[str, Optional[List[float]], Optional[List[float]]]] = []
    for u in sorted(usernames):
        f = face_map.get(u)
        v = voice_map.get(u)
        if f is None and v is None:
            continue
        if not args.allow_partial:
            if f is None or v is None:
                print(f"skip {u}: need both face and voice (use --allow-partial)", file=sys.stderr)
                continue
        to_insert.append((u, f, v))

    print(f"Prepared {len(to_insert)} user rows (from {len(usernames)} names in sources).")

    if args.dry_run:
        for row in to_insert[:5]:
            print(" sample:", row[0], "face_dim", len(row[1] or []), "voice_dim", len(row[2] or []))
        if len(to_insert) > 5:
            print(" ...")
        return 0

    conn = connect_mysql(args)
    try:
        with conn.cursor() as cur:
            if args.skip_existing:
                cur.execute("SELECT username FROM users")
                existing = {r["username"] for r in cur.fetchall()}
            else:
                existing = set()

            inserted = 0
            for username, fe, ve in to_insert:
                if username in existing:
                    continue
                cur.execute(
                    """
                    INSERT INTO users (username, face_embedding, voice_embedding)
                    VALUES (%s, %s, %s)
                    """,
                    (
                        username,
                        json.dumps(fe) if fe is not None else None,
                        json.dumps(ve) if ve is not None else None,
                    ),
                )
                inserted += 1
        conn.commit()
        print(f"Inserted {inserted} users.")
    finally:
        conn.close()

    return 0


if __name__ == "__main__":
    raise SystemExit(main())
