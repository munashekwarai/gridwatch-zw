"""GridWatch telemetry, event, analytics, and dashboard API."""
import os
from datetime import datetime,timezone
from pathlib import Path
from fastapi import FastAPI,HTTPException,Query
from fastapi.responses import HTMLResponse
from pydantic import BaseModel,Field
from .analytics import daily
from .models import Reading,SIMULATED_LABEL
from .repository import Repository
from .service import TelemetryService
from .simulator import generate
class Input(BaseModel):
 timestamp:datetime;grid_voltage:float=Field(ge=0,le=300);battery_percent:float=Field(ge=0,le=100);battery_voltage:float=Field(ge=0,le=100);solar_watts:float=Field(ge=0,le=100000);load_watts:float=Field(ge=0,le=100000);source:str=Field(default='device',min_length=1,max_length=100)
repository=Repository(os.getenv('GRIDWATCH_DB',':memory:'));service=TelemetryService(repository);app=FastAPI(title='GridWatch ZW',version='0.2.0')
@app.get('/',response_class=HTMLResponse)
def dashboard():return Path(__file__).with_name('static').joinpath('index.html').read_text()
@app.get('/health')
def health():return {'status':'ok','latest_reading_at':repository.latest().timestamp.isoformat() if repository.latest() else None}
@app.post('/telemetry',status_code=201)
def ingest(value:Input):
 try:saved,event=service.ingest(Reading(**value.model_dump()))
 except ValueError as exc:raise HTTPException(409,str(exc)) from None
 return {'reading':saved.to_dict(),'event':event.to_dict() if event else None}
@app.get('/telemetry/latest')
def latest():
 value=repository.latest()
 if not value:raise HTTPException(404,'no telemetry available')
 return value.to_dict()
@app.get('/events')
def events(limit:int=Query(100,ge=1,le=1000)):return [x.to_dict() for x in repository.events(limit)]
@app.get('/analytics/daily')
def analytics(day:datetime|None=None):return daily(repository,day or datetime.now(timezone.utc))
@app.post('/simulator/run')
def simulate(count:int=Query(96,ge=1,le=10000),seed:int=263):
 start=(repository.latest().timestamp if repository.latest() else datetime.now(timezone.utc).replace(hour=0,minute=0,second=0,microsecond=0))
 if repository.latest():start=start.replace(microsecond=0)+__import__('datetime').timedelta(minutes=15)
 results=service.ingest_batch(generate(start,count=count,seed=seed));return {'label':SIMULATED_LABEL,'readings':len(results),'events':sum(x[1] is not None for x in results)}
