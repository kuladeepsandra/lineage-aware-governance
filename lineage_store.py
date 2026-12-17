"""Load events into SQLite together with the catalogue versions that the policy used."""
import glob, json, os, sqlite3

HERE = os.path.dirname(os.path.abspath(__file__))


def open_store(events):
    db = sqlite3.connect(":memory:")
    db.execute("CREATE TABLE ol_events (event TEXT NOT NULL)")
    db.execute("CREATE TABLE catalogue (bundle_version TEXT, asset TEXT, owner TEXT, PRIMARY KEY (bundle_version, asset))")
    for p in glob.glob(os.path.join(HERE, "replay", "state", "*.json")):
        version = os.path.basename(p)[:-len(".json")]
        with open(p, encoding="utf-8") as f:
            for name, a in json.load(f)["assets"].items():
                db.execute("INSERT INTO catalogue VALUES (?, ?, ?)", (version, name, a["owner"]))
    db.executemany("INSERT INTO ol_events VALUES (?)", [(json.dumps(e),) for e in events])
    return db


def query(db, name):
    with open(os.path.join(HERE, "queries", name), encoding="utf-8") as f:
        cur = db.execute(f.read())
    return [c[0] for c in cur.description], cur.fetchall()
