from __future__ import annotations

import time
from pathlib import Path

import typer

from jarvis_agent.assistant import JarvisAgent
from jarvis_agent.config import AppConfig
from jarvis_agent.scheduler import UploadScheduler

app = typer.Typer(help="Jarvis-like AI assistant for Q&A + scheduled social uploads.")


@app.command()
def ask(question: str) -> None:
    """Ask the agent anything."""
    agent = JarvisAgent(AppConfig.from_env())
    typer.echo(agent.answer(question))


@app.command()
def files(folder: str | None = None) -> None:
    """List files in one of your folders."""
    agent = JarvisAgent(AppConfig.from_env())
    for file_path in agent.list_files(folder):
        typer.echo(str(file_path))


@app.command()
def upload_now(
    platform: str = typer.Option(..., help="youtube|facebook|instagram"),
    file_path: Path = typer.Option(..., exists=True),
    title: str = typer.Option(...),
    description: str = typer.Option(""),
) -> None:
    """Upload a video immediately."""
    agent = JarvisAgent(AppConfig.from_env())
    url = agent.run_upload(
        platform=platform.lower(),
        file_path=str(file_path),
        title=title,
        description=description,
        publish_at=time_now_iso(),
    )
    typer.echo(f"Uploaded: {url}")


@app.command()
def schedule_upload(
    platform: str = typer.Option(..., help="youtube|facebook|instagram"),
    file_path: Path = typer.Option(..., exists=True),
    title: str = typer.Option(...),
    description: str = typer.Option(""),
    publish_at: str = typer.Option(..., help="ISO datetime, e.g., 2026-12-05T19:30:00"),
    timezone_name: str = typer.Option("UTC", help="IANA timezone name"),
) -> None:
    """Schedule a video upload for later."""
    agent = JarvisAgent(AppConfig.from_env())
    scheduler = UploadScheduler(agent)
    scheduler.start()
    message = scheduler.schedule_upload(
        platform=platform.lower(),
        file_path=str(file_path),
        title=title,
        description=description,
        publish_at_iso=publish_at,
        timezone_name=timezone_name,
    )
    typer.echo(message)
    typer.echo("Scheduler is running. Press Ctrl+C to stop.")
    try:
        while True:
            time.sleep(1)
    except KeyboardInterrupt:
        scheduler.shutdown()


def time_now_iso():
    from datetime import datetime, timezone

    return datetime.now(timezone.utc)


if __name__ == "__main__":
    app()
