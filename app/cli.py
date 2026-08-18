import typer
app=typer.Typer()
@app.command()
def simulate(): print("SIMULATED TELEMETRY: use POST /telemetry for generated readings")
if __name__=="__main__":app()
