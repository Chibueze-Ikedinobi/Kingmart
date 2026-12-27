import sqlite3, sys
from pathlib import Path
src, dest = map(Path,sys.argv[1:])
if not src.is_file() or dest.exists():
    sys.exit("Check source path and choose a new destination")
dest.parent.mkdir(exist_ok=True,parents=True)
with sqlite3.connect(src) as a, sqlite3.connect(dest) as b:
    a.backup(b)
    assert b.execute("PRAGMA integrity_check").fetchone()==("ok",)
    query="SELECT id,item FROM orders ORDER BY id"
    rows=b.execute(query).fetchall()
    assert rows==a.execute(query).fetchall()
    print("Verified",len(rows),"orders in",dest)
