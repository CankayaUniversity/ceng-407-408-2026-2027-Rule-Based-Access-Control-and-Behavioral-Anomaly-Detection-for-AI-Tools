"""Local request ledger. Legacy CSV files are read once, never rewritten."""
import csv,sqlite3
from pathlib import Path
from contextlib import closing
ROOT=Path(__file__).resolve().parent
DB=ROOT/'activity.sqlite3'
PREFIX={'ADM-001':'A','USR-001':'U','CLI':'C','Archive':'L'}

def insert(db,r):
    actor=r.get('user_id')
    if actor not in PREFIX: actor='Archive'
    seq=db.execute('SELECT COALESCE(MAX(seq),0)+1 FROM events WHERE user_id=?',(actor,)).fetchone()[0]
    key=PREFIX[actor]+str(seq)
    db.execute('INSERT INTO events VALUES (?,?,?,?,?,?,?,?,?,?)',
               (key,seq,actor,r['utc'],r['session'],r['tool'],r['decision'],r['reason'],float(r['check_us']),r.get('outcome','Unrecorded')))
    return key

def prepare(db):
    if db.execute("SELECT 1 FROM sqlite_master WHERE name='events'").fetchone():return
    db.execute('BEGIN IMMEDIATE')
    if db.execute("SELECT 1 FROM sqlite_master WHERE name='events'").fetchone():return
    db.execute('''CREATE TABLE events(request_id TEXT PRIMARY KEY,seq INTEGER,user_id TEXT,utc TEXT,session TEXT,
               tool TEXT,decision TEXT,reason TEXT,check_us REAL,outcome TEXT,UNIQUE(user_id,seq))''')
    rows=[]
    for file in ('activity.csv','activity_v2.csv'):
        path=ROOT/file
        if path.exists():
            with path.open(encoding='utf-8-sig',newline='') as f:rows.extend(csv.DictReader(f))
    for r in sorted(rows,key=lambda x:x['utc']):insert(db,r)

def append(row):
    with closing(sqlite3.connect(DB)) as db,db:
        prepare(db)
        if not db.in_transaction:db.execute('BEGIN IMMEDIATE')
        return insert(db,row)

def history():
    with closing(sqlite3.connect(DB)) as db,db:
        prepare(db)
        db.row_factory=sqlite3.Row
        return [dict(r) for r in db.execute('SELECT * FROM events ORDER BY utc,rowid')]
