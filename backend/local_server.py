"""Serve both API and static frontend locally at /demo/ (same-origin)."""
from fastapi.staticfiles import StaticFiles
from .main import ROOT, app

app.mount(
    "/demo",
    StaticFiles(directory=str(ROOT / "frontend"), html=True),
    name="local-demo",
)
