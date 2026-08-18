"""Deterministic synthetic telemetry; never represents national grid data."""
import math,random
from datetime import datetime,timedelta,timezone
from .models import Reading,SIMULATED_LABEL

def generate(start:datetime,count=96,interval_minutes=15,seed=263,outages=((20,28),(65,70))):
 if start.tzinfo is None:raise ValueError('start must include a timezone')
 if not 1<=count<=10000:raise ValueError('count must be between 1 and 10000')
 rng=random.Random(seed);battery=82.0;values=[]
 for index in range(count):
  hour=(start+timedelta(minutes=index*interval_minutes)).hour+((start.minute+index*interval_minutes)%60)/60
  solar=max(0,2800*math.sin(math.pi*(hour-6)/12))+rng.uniform(-40,40);solar=max(0,solar)
  load=max(100,650+rng.uniform(-120,180));down=any(a<=index<b for a,b in outages);grid=0 if down else 228+rng.uniform(-4,4)
  battery=max(5,min(100,battery+(solar-load)*(interval_minutes/60)/4800*100 if down else battery+.08))
  values.append(Reading(timestamp=start+timedelta(minutes=index*interval_minutes),grid_voltage=round(grid,2),battery_percent=round(battery,2),battery_voltage=round(44+ battery/100*10,2),solar_watts=round(solar,2),load_watts=round(load,2),source=SIMULATED_LABEL))
 return values
