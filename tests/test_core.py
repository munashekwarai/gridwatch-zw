from datetime import datetime,timedelta,timezone
from app.core import Reading,analyze
def rr(t,v,b=80,s=100):return Reading(t,v,b,48,s,200)
def test_outage_and_availability():
 t=datetime.now(timezone.utc);a=analyze([rr(t,230),rr(t+timedelta(hours=1),0),rr(t+timedelta(hours=2),230)])
 assert a["availability_percent"]==50 and [e["type"] for e in a["events"]]==["OUTAGE","RESTORED"] and a["label"]=="SIMULATED TELEMETRY"
def test_dashboard_is_honest():
 from app.api import dashboard
 assert "SIMULATED TELEMETRY" in dashboard()
