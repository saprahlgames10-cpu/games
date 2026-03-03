from __future__ import annotations

from dataclasses import dataclass
import os


@dataclass(slots=True)
class AppConfig:
    """Configuration loaded from environment variables."""

    openai_api_key: str | None
    openai_model: str
    default_watch_dir: str

    # YouTube
    youtube_client_secrets_file: str | None
    youtube_token_file: str

    # Facebook
    facebook_page_id: str | None
    facebook_page_access_token: str | None

    # Instagram
    instagram_business_account_id: str | None
    instagram_access_token: str | None
    instagram_video_base_url: str | None

    @classmethod
    def from_env(cls) -> "AppConfig":
        return cls(
            openai_api_key=os.getenv("OPENAI_API_KEY"),
            openai_model=os.getenv("OPENAI_MODEL", "gpt-4o-mini"),
            default_watch_dir=os.getenv("JARVIS_WATCH_DIR", os.getcwd()),
            youtube_client_secrets_file=os.getenv("YOUTUBE_CLIENT_SECRETS_FILE"),
            youtube_token_file=os.getenv("YOUTUBE_TOKEN_FILE", "youtube_token.json"),
            facebook_page_id=os.getenv("FACEBOOK_PAGE_ID"),
            facebook_page_access_token=os.getenv("FACEBOOK_PAGE_ACCESS_TOKEN"),
            instagram_business_account_id=os.getenv("INSTAGRAM_BUSINESS_ACCOUNT_ID"),
            instagram_access_token=os.getenv("INSTAGRAM_ACCESS_TOKEN"),
            instagram_video_base_url=os.getenv("INSTAGRAM_VIDEO_BASE_URL"),
        )
