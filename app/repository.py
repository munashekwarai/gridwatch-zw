"""SQLite telemetry, transition, and outage persistence."""
import sqlite3
from datetime import datetime,timezone
from pathlib import Path
from .models import EventKind,GridEvent,Reading
class Repository:
 def __init__(self,path=":memory:"):
  if path!=":memory:":Path(path).parent.mkdir(parents=True,exist_ok=True)
  self.db=sqlite3.connect(path,check_same_thread=False);self.db.row_factory=sqlite3.Row
  self.db.executescript('''PRAGMA foreign_keys=ON;
  CREATE TABLE IF NOT EXISTS readings(id INTEGER PRIMARY KEY,timestamp TEXT UNIQUE NOT NULL,grid_voltage REAL NOT NULL,battery_percent REAL NOT NULL,battery_voltage REAL NOT NULL,solar_watts REAL NOT NULL,load_watts REAL NOT NULL,source TEXT NOT NULL);
  CREATE TABLE IF NOT EXISTS events(id INTEGER PRIMARY KEY,kind TEXT NOT NULL,occurred_at TEXT NOT NULL,reading_id INTEGER NOT NULL REFERENCES readings(id),outage_started_at TEXT,duration_seconds REAL);
  CREATE INDEX IF NOT EXISTS readings_time ON readings(timestamp);CREATE INDEX IF NOT EXISTS events_time ON events(occurred_at);''')
 def add_reading(self,r:Reading)->Reading:
  cur=self.db.execute('INSERT INTO readings(timestamp,grid_voltage,battery_percent,battery_voltage,solar_watts,load_watts,source) VALUES(?,?,?,?,?,?,?)',(r.timestamp.astimezone(timezone.utc).isoformat(),r.grid_voltage,r.battery_percent,r.battery_voltage,r.solar_watts,r.load_watts,r.source));self.db.commit();return self.get_reading(cur.lastrowid)
 def get_reading(self,id):
  x=self.db.execute('SELECT * FROM readings WHERE id=?',(id,)).fetchone()
  if not x:raise KeyError(f"reading {id} not found")
  return Reading(id=x['id'],timestamp=datetime.fromisoformat(x['timestamp']),grid_voltage=x['grid_voltage'],battery_percent=x['battery_percent'],battery_voltage=x['battery_voltage'],solar_watts=x['solar_watts'],load_watts=x['load_watts'],source=x['source'])
 def latest(self):
  x=self.db.execute('SELECT id FROM readings ORDER BY timestamp DESC LIMIT 1').fetchone();return self.get_reading(x[0]) if x else None
 def before(self,timestamp):
  x=self.db.execute('SELECT id FROM readings WHERE timestamp<? ORDER BY timestamp DESC LIMIT 1',(timestamp.astimezone(timezone.utc).isoformat(),)).fetchone();return self.get_reading(x[0]) if x else None
 def between(self,start,end):return [self.get_reading(x[0]) for x in self.db.execute('SELECT id FROM readings WHERE timestamp>=? AND timestamp<=? ORDER BY timestamp',(start.astimezone(timezone.utc).isoformat(),end.astimezone(timezone.utc).isoformat()))]
 def add_event(self,e:GridEvent):
  cur=self.db.execute('INSERT INTO events(kind,occurred_at,reading_id,outage_started_at,duration_seconds) VALUES(?,?,?,?,?)',(e.kind.value,e.occurred_at.isoformat(),e.reading_id,e.outage_started_at.isoformat() if e.outage_started_at else None,e.duration_seconds));self.db.commit();return GridEvent(**{**e.__dict__,"id":cur.lastrowid}) if hasattr(e,"__dict__") else self.events(1)[0]
 def events(self,limit=100):
  rows=self.db.execute('SELECT * FROM events ORDER BY occurred_at DESC LIMIT ?',(max(1,min(limit,1000)),));return [GridEvent(id=x['id'],kind=EventKind(x['kind']),occurred_at=datetime.fromisoformat(x['occurred_at']),reading_id=x['reading_id'],outage_started_at=datetime.fromisoformat(x['outage_started_at']) if x['outage_started_at'] else None,duration_seconds=x['duration_seconds']) for x in rows]
 def open_outage(self):
  events=self.events(1);return events[0] if events and events[0].kind is EventKind.OUTAGE else None
