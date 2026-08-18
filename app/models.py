"""Validated energy telemetry and outage domain models."""
from __future__ import annotations
from dataclasses import asdict,dataclass
from datetime import datetime,timezone
from enum import StrEnum

SIMULATED_LABEL="SIMULATED TELEMETRY"
class GridState(StrEnum): UP="UP"; DOWN="DOWN"
class EventKind(StrEnum): OUTAGE="OUTAGE"; RESTORATION="RESTORATION"
@dataclass(frozen=True,slots=True)
class Reading:
 timestamp:datetime;grid_voltage:float;battery_percent:float;battery_voltage:float;solar_watts:float;load_watts:float
 source:str="device";id:int|None=None
 def __post_init__(self):
  if self.timestamp.tzinfo is None:raise ValueError("timestamp must include a timezone")
  bounds=(("grid_voltage",self.grid_voltage,0,300),("battery_percent",self.battery_percent,0,100),("battery_voltage",self.battery_voltage,0,100),("solar_watts",self.solar_watts,0,100_000),("load_watts",self.load_watts,0,100_000))
  for name,value,low,high in bounds:
   if not low<=value<=high:raise ValueError(f"{name} must be between {low} and {high}")
  if not self.source.strip() or len(self.source)>100:raise ValueError("source must contain 1 to 100 characters")
 @property
 def grid_state(self):return GridState.UP if self.grid_voltage>=180 else GridState.DOWN
 def to_dict(self):
  value=asdict(self);value["timestamp"]=self.timestamp.astimezone(timezone.utc).isoformat();value["grid_state"]=self.grid_state.value;return value
@dataclass(frozen=True,slots=True)
class GridEvent:
 kind:EventKind;occurred_at:datetime;reading_id:int;outage_started_at:datetime|None=None;duration_seconds:float|None=None;id:int|None=None
 def to_dict(self):
  value=asdict(self);value["kind"]=self.kind.value
  for key in ("occurred_at","outage_started_at"):value[key]=value[key].isoformat() if value[key] else None
  return value
