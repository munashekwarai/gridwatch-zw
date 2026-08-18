from datetime import datetime
from fastapi import FastAPI
from pydantic import BaseModel
from .core import Reading,analyze
app=FastAPI(title="GridWatch ZW")
readings=[]
class Input(BaseModel):
 timestamp:datetime;grid_voltage:float;battery_percent:float;battery_voltage:float;solar_watts:float;load_watts:float
@app.post("/telemetry")
def ingest(x:Input): readings.append(Reading(**x.model_dump()));return {"accepted":True,"label":"SIMULATED TELEMETRY"}
@app.get("/analytics")
def analytics():return analyze(readings)
from fastapi.responses import HTMLResponse
@app.get("/",response_class=HTMLResponse)
def dashboard():
 return """<!doctype html><html><head><meta charset='utf-8'><title>GridWatch ZW</title><style>body{font:16px system-ui;max-width:760px;margin:4rem auto;background:#071626;color:#e7f5ff}article{padding:2rem;border:1px solid #2b6685;border-radius:16px}strong{color:#5eead4}</style></head><body><article><h1>GridWatch ZW</h1><p><strong>SIMULATED TELEMETRY</strong></p><p id='summary'>Loading operational analytics…</p></article><script>fetch('/analytics').then(r=>r.json()).then(x=>summary.textContent=`Availability: ${x.availability_percent}% · Minimum battery: ${x.minimum_battery_percent ?? 'no readings'} · Events: ${x.events.length}`)</script></body></html>"""
