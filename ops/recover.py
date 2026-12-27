"""Restore a SQLite backup into a new file and verify its order data."""
import argparse
import sqlite3
from contextlib import closing
from pathlib import Path


def recover(src, dest):
    if not src.is_file() or dest.exists():
        raise ValueError("Check source path and choose a new destination")
    dest.parent.mkdir(exist_ok=True, parents=True)
    # Reserve the destination exclusively; never overwrite another database.
    with dest.open("xb"):
        pass
    try:
        query = "SELECT id,item FROM orders ORDER BY id"
        with closing(sqlite3.connect(src.resolve().as_uri() + "?mode=ro", uri=True)) as a:
            with closing(sqlite3.connect(dest)) as b:
                a.backup(b)
                if b.execute("PRAGMA integrity_check").fetchone() != ("ok",):
                    raise ValueError("Restored database failed integrity check")
                rows = b.execute(query).fetchall()
                if rows != a.execute(query).fetchall():
                    raise ValueError("Restored orders differ from source; pause writes and retry")
                return len(rows)
    except Exception:
        dest.unlink(missing_ok=True)
        raise


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("source", type=Path)
    parser.add_argument("destination", type=Path)
    args = parser.parse_args()
    try:
        count = recover(args.source, args.destination)
    except (OSError, sqlite3.Error, ValueError) as error:
        parser.exit(1, f"Recovery failed: {error}\n")
    print(f"Verified {count} orders in {args.destination}")


if __name__ == "__main__":
    main()
