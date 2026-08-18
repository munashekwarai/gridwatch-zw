"""Compatibility exports for the domain analytics API."""
from .analytics import daily
from .models import Reading

def analyze(readings):
 from .repository import Repository
 from .service import TelemetryService
 if not readings:return {'label':'SIMULATED TELEMETRY','availability_percent':100.0,'minimum_battery_percent':None,'solar_wh':0,'events':[]}
 repo=Repository();TelemetryService(repo).ingest_batch(readings);value=daily(repo,readings[0].timestamp)
 return {'label':value['label'],'availability_percent':value['availability_percent'],'minimum_battery_percent':value['minimum_battery_percent'],'solar_wh':value['solar_wh'],'events':[x.to_dict() for x in reversed(repo.events())]}
