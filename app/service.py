"""Ordered ingestion and grid transition detection."""
import sqlite3
from .models import EventKind,GridEvent,GridState,Reading
from .repository import Repository
class TelemetryService:
 def __init__(self,repository:Repository):self.repository=repository
 def ingest(self,r:Reading):
  latest=self.repository.latest()
  if latest and r.timestamp<=latest.timestamp:raise ValueError("readings must arrive in strictly increasing timestamp order")
  saved=self.repository.add_reading(r);event=None
  if latest and latest.grid_state is not saved.grid_state:
   if saved.grid_state is GridState.DOWN:event=GridEvent(EventKind.OUTAGE,saved.timestamp,saved.id,outage_started_at=saved.timestamp)
   else:
    outage=self.repository.open_outage();started=outage.occurred_at if outage else latest.timestamp
    event=GridEvent(EventKind.RESTORATION,saved.timestamp,saved.id,outage_started_at=started,duration_seconds=(saved.timestamp-started).total_seconds())
   event=self.repository.add_event(event)
  return saved,event
 def ingest_batch(self,values):
  results=[]
  for value in sorted(values,key=lambda x:x.timestamp):results.append(self.ingest(value))
  return results
