from __future__ import annotations

from datetime import datetime
from pathlib import Path

from openai import OpenAI

from jarvis_agent.config import AppConfig
from jarvis_agent.uploaders import FacebookUploader, InstagramUploader, UploadJob, YouTubeUploader


class JarvisAgent:
    """A local AI helper that can answer questions and schedule social uploads."""

    def __init__(self, config: AppConfig) -> None:
        self.config = config
        self._openai_client = OpenAI(api_key=config.openai_api_key) if config.openai_api_key else None

    def answer(self, question: str) -> str:
        if not self._openai_client:
            return (
                "OPENAI_API_KEY is not set. I can still manage files/schedules, "
                "but AI answers require an API key."
            )

        response = self._openai_client.responses.create(
            model=self.config.openai_model,
            input=[
                {
                    "role": "system",
                    "content": "You are Jarvis, a concise and practical personal assistant.",
                },
                {"role": "user", "content": question},
            ],
        )
        return response.output_text

    def list_files(self, folder: str | Path | None = None) -> list[Path]:
        base = Path(folder or self.config.default_watch_dir).expanduser().resolve()
        return sorted(p for p in base.iterdir() if p.is_file())

    def run_upload(self, platform: str, file_path: str, title: str, description: str, publish_at: datetime) -> str:
        job = UploadJob(
            platform=platform,
            video_path=Path(file_path).expanduser().resolve(),
            title=title,
            description=description,
            publish_at=publish_at,
        )

        if platform == "youtube":
            if not self.config.youtube_client_secrets_file:
                raise ValueError("YOUTUBE_CLIENT_SECRETS_FILE is required for YouTube uploads.")
            return YouTubeUploader(
                client_secrets_file=self.config.youtube_client_secrets_file,
                token_file=self.config.youtube_token_file,
            ).upload_video(job)

        if platform == "facebook":
            if not self.config.facebook_page_id or not self.config.facebook_page_access_token:
                raise ValueError("FACEBOOK_PAGE_ID and FACEBOOK_PAGE_ACCESS_TOKEN are required.")
            return FacebookUploader(
                self.config.facebook_page_id,
                self.config.facebook_page_access_token,
            ).upload_video(job)

        if platform == "instagram":
            if not self.config.instagram_business_account_id or not self.config.instagram_access_token:
                raise ValueError(
                    "INSTAGRAM_BUSINESS_ACCOUNT_ID and INSTAGRAM_ACCESS_TOKEN are required."
                )
            return InstagramUploader(
                self.config.instagram_business_account_id,
                self.config.instagram_access_token,
                self.config.instagram_video_base_url,
            ).upload_video(job)

        raise ValueError(f"Unsupported platform: {platform}")
