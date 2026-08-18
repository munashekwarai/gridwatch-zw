"""Time-weighted availability and energy analytics."""
from datetime import datetime,timedelta,timezone
from .models import GridState,SIMULATED_LABEL
from .repository import Repository

def daily(repository:Repository,day:datetime):
 start=day.astimezone(timezone.utc).replace(hour=0,minute=0,second=0,microsecond=0);end=start+timedelta(days=1)
 readings=repository.between(start,end);previous=repository.before(start)
 if previous:readings.insert(0,previous)
 if not readings:return {"date":start.date().isoformat(),"coverage_seconds":0,"availability_percent":None,"solar_wh":0,"load_wh":0,"minimum_battery_percent":None,"outage_count":0,"label":SIMULATED_LABEL}
 up=coverage=solar_wh=load_wh=0.0;minimum=min(x.battery_percent for x in readings)
 for left,right in zip(readings,readings[1:]):
  seg_start=max(left.timestamp,start);seg_end=min(right.timestamp,end);seconds=max(0,(seg_end-seg_start).total_seconds())
  coverage+=seconds
  if left.grid_state is GridState.UP:up+=seconds
  solar_wh+=(left.solar_watts+right.solar_watts)/2*seconds/3600;load_wh+=(left.load_watts+right.load_watts)/2*seconds/3600
 outages=sum(1 for x in repository.events(1000) if x.kind.value=='OUTAGE' and start<=x.occurred_at<end)
 return {"date":start.date().isoformat(),"coverage_seconds":round(coverage,2),"availability_percent":round(up/coverage*100,2) if coverage else None,"solar_wh":round(solar_wh,2),"load_wh":round(load_wh,2),"minimum_battery_percent":minimum,"outage_count":outages,"label":SIMULATED_LABEL}
