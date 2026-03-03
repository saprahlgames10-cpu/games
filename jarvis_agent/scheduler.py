from __future__ import annotations

from datetime import datetime
from zoneinfo import ZoneInfo

from apscheduler.schedulers.background import BackgroundScheduler

from jarvis_agent.assistant import JarvisAgent


class UploadScheduler:
    def __init__(self, agent: JarvisAgent) -> None:
        self.agent = agent
        self.scheduler = BackgroundScheduler()

    def start(self) -> None:
        if not self.scheduler.running:
            self.scheduler.start()

    def shutdown(self) -> None:
        if self.scheduler.running:
            self.scheduler.shutdown(wait=False)

    def schedule_upload(
        self,
        platform: str,
        file_path: str,
        title: str,
        description: str,
        publish_at_iso: str,
        timezone_name: str = "UTC",
    ) -> str:
        tz = ZoneInfo(timezone_name)
        publish_at = datetime.fromisoformat(publish_at_iso)
        if publish_at.tzinfo is None:
            publish_at = publish_at.replace(tzinfo=tz)

        self.scheduler.add_job(
            self.agent.run_upload,
            trigger="date",
            run_date=publish_at,
            kwargs={
                "platform": platform,
                "file_path": file_path,
                "title": title,
                "description": description,
                "publish_at": publish_at,
            },
        )

        return (
            f"Scheduled {platform} upload for {file_path} at "
            f"{publish_at.astimezone(tz).isoformat()}"
        )
