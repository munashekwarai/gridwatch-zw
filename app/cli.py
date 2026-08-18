import json,typer
from datetime import datetime,timezone
from .analytics import daily
from .models import SIMULATED_LABEL
from .repository import Repository
from .service import TelemetryService
from .simulator import generate
app=typer.Typer(no_args_is_help=True)
@app.command()
def simulate(database:str='./data/gridwatch.db',count:int=96,seed:int=263):
 repo=Repository(database);start=datetime.now(timezone.utc).replace(hour=0,minute=0,second=0,microsecond=0);values=TelemetryService(repo).ingest_batch(generate(start,count,seed=seed));print(json.dumps({'label':SIMULATED_LABEL,'readings':len(values),'events':len(repo.events())}))
@app.command()
def report(database:str='./data/gridwatch.db',day:str|None=None):
 value=datetime.fromisoformat(day).replace(tzinfo=timezone.utc) if day else datetime.now(timezone.utc);print(json.dumps(daily(Repository(database),value),indent=2))
if __name__=='__main__':app()
