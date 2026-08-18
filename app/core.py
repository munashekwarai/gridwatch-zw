from dataclasses import dataclass,asdict
from datetime import datetime,timezone
@dataclass(frozen=True)
class Reading:
 timestamp:datetime;grid_voltage:float;battery_percent:float;battery_voltage:float;solar_watts:float;load_watts:float;source:str="SIMULATED TELEMETRY"
 def __post_init__(self):
  if not 0<=self.battery_percent<=100:raise ValueError("battery percent outside 0..100")
  if min(self.grid_voltage,self.battery_voltage,self.solar_watts,self.load_watts)<0:raise ValueError("negative telemetry")
 @property
 def grid_up(self):return self.grid_voltage>=180
def analyze(readings):
 r=sorted(readings,key=lambda x:x.timestamp);events=[]
 for a,b in zip(r,r[1:]):
  if a.grid_up!=b.grid_up:events.append({"type":"RESTORED" if b.grid_up else "OUTAGE","at":b.timestamp.isoformat()})
 seconds=sum((b.timestamp-a.timestamp).total_seconds() for a,b in zip(r,r[1:]) if a.grid_up);total=(r[-1].timestamp-r[0].timestamp).total_seconds() if len(r)>1 else 0
 return {"label":"SIMULATED TELEMETRY","availability_percent":round(seconds/total*100,2) if total else 100.0,"minimum_battery_percent":min((x.battery_percent for x in r),default=None),"solar_wh":round(sum(a.solar_watts*(b.timestamp-a.timestamp).total_seconds()/3600 for a,b in zip(r,r[1:])),2),"events":events}
