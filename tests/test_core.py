from datetime import datetime,timedelta,timezone
import pytest
from app.analytics import daily
from app.models import EventKind,GridState,Reading,SIMULATED_LABEL
from app.repository import Repository
from app.service import TelemetryService
from app.simulator import generate

def reading(at,voltage=230,battery=80,solar=100,load=200,source='meter'):
 return Reading(at,voltage,battery,48,solar,load,source)

def test_reading_validation_and_grid_state():
 now=datetime(2026,1,1,tzinfo=timezone.utc);assert reading(now,230).grid_state is GridState.UP;assert reading(now,0).grid_state is GridState.DOWN
 with pytest.raises(ValueError,match='timezone'):reading(datetime(2026,1,1))
 with pytest.raises(ValueError,match='battery'):reading(now,battery=101)

def test_ingestion_detects_outage_and_restoration_duration():
 repo=Repository();service=TelemetryService(repo);start=datetime(2026,1,1,tzinfo=timezone.utc)
 assert service.ingest(reading(start))[1] is None
 outage=service.ingest(reading(start+timedelta(minutes=15),0))[1];restored=service.ingest(reading(start+timedelta(minutes=45),230))[1]
 assert outage.kind is EventKind.OUTAGE;assert restored.kind is EventKind.RESTORATION;assert restored.duration_seconds==1800

def test_out_of_order_and_duplicate_telemetry_is_rejected():
 service=TelemetryService(Repository());at=datetime(2026,1,1,tzinfo=timezone.utc);service.ingest(reading(at))
 with pytest.raises(ValueError,match='strictly increasing'):service.ingest(reading(at))

def test_daily_analytics_are_time_weighted_and_integrate_energy():
 repo=Repository();service=TelemetryService(repo);start=datetime(2026,1,1,tzinfo=timezone.utc)
 service.ingest_batch([reading(start,230,80,100,200),reading(start+timedelta(hours=1),0,70,300,400),reading(start+timedelta(hours=2),230,60,500,600)])
 value=daily(repo,start);assert value['availability_percent']==50;assert value['coverage_seconds']==7200
 assert value['solar_wh']==600;assert value['load_wh']==800;assert value['minimum_battery_percent']==60;assert value['outage_count']==1

def test_no_data_is_explicit_not_perfect_availability():
 value=daily(Repository(),datetime(2026,1,1,tzinfo=timezone.utc));assert value['availability_percent'] is None;assert value['coverage_seconds']==0

def test_simulator_is_deterministic_and_honestly_labelled():
 start=datetime(2026,1,1,tzinfo=timezone.utc);a=generate(start,count=30,seed=7);b=generate(start,count=30,seed=7)
 assert a==b;assert all(x.source==SIMULATED_LABEL for x in a);assert any(x.grid_state is GridState.DOWN for x in a)
