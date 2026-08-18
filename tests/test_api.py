from fastapi.testclient import TestClient
from app import api
from app.repository import Repository
from app.service import TelemetryService

def client(monkeypatch):
 repo=Repository();monkeypatch.setattr(api,'repository',repo);monkeypatch.setattr(api,'service',TelemetryService(repo));return TestClient(api.app)
def payload(at,voltage):return {'timestamp':at,'grid_voltage':voltage,'battery_percent':75,'battery_voltage':51,'solar_watts':400,'load_watts':600,'source':'test-meter'}
def test_api_ingestion_events_and_analytics(monkeypatch):
 http=client(monkeypatch);assert http.post('/telemetry',json=payload('2026-01-01T00:00:00Z',230)).status_code==201
 outage=http.post('/telemetry',json=payload('2026-01-01T01:00:00Z',0));assert outage.json()['event']['kind']=='OUTAGE'
 assert http.get('/telemetry/latest').json()['grid_state']=='DOWN';assert http.get('/events').json()[0]['kind']=='OUTAGE'
 value=http.get('/analytics/daily?day=2026-01-01T00:00:00Z').json();assert value['availability_percent']==100;assert value['label']=='SIMULATED TELEMETRY'
def test_simulator_and_dashboard_are_explicit(monkeypatch):
 http=client(monkeypatch);result=http.post('/simulator/run?count=30&seed=9').json();assert result['label']=='SIMULATED TELEMETRY';assert result['readings']==30
 page=http.get('/');assert page.status_code==200;assert 'Not Zimbabwe national electricity data' in page.text
def test_duplicate_timestamp_returns_conflict(monkeypatch):
 http=client(monkeypatch);value=payload('2026-01-01T00:00:00Z',230);assert http.post('/telemetry',json=value).status_code==201;assert http.post('/telemetry',json=value).status_code==409
