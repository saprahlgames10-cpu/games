from __future__ import annotations

from dataclasses import dataclass
from datetime import datetime, timezone
from pathlib import Path
from typing import Any

import requests


def _utc_timestamp(dt: datetime) -> int:
    if dt.tzinfo is None:
        dt = dt.replace(tzinfo=timezone.utc)
    return int(dt.astimezone(timezone.utc).timestamp())


@dataclass(slots=True)
class UploadJob:
    platform: str
    video_path: Path
    title: str
    description: str
    publish_at: datetime


class YouTubeUploader:
    """Uploads local videos to YouTube using OAuth user credentials."""

    def __init__(self, client_secrets_file: str, token_file: str = "youtube_token.json") -> None:
        self.client_secrets_file = client_secrets_file
        self.token_file = token_file

    def upload_video(self, job: UploadJob) -> str:
        from google.auth.transport.requests import Request
        from google.oauth2.credentials import Credentials
        from google_auth_oauthlib.flow import InstalledAppFlow
        from googleapiclient.discovery import build
        from googleapiclient.http import MediaFileUpload

        scopes = ["https://www.googleapis.com/auth/youtube.upload"]
        creds = None

        token_path = Path(self.token_file)
        if token_path.exists():
            creds = Credentials.from_authorized_user_file(str(token_path), scopes)

        if not creds or not creds.valid:
            if creds and creds.expired and creds.refresh_token:
                creds.refresh(Request())
            else:
                flow = InstalledAppFlow.from_client_secrets_file(self.client_secrets_file, scopes)
                creds = flow.run_local_server(port=0)
            token_path.write_text(creds.to_json(), encoding="utf-8")

        youtube = build("youtube", "v3", credentials=creds)

        body: dict[str, Any] = {
            "snippet": {
                "title": job.title,
                "description": job.description,
                "categoryId": "22",
            },
            "status": {
                "privacyStatus": "private",
                "publishAt": job.publish_at.astimezone(timezone.utc).isoformat(),
            },
        }

        media = MediaFileUpload(str(job.video_path), chunksize=-1, resumable=True)
        request = youtube.videos().insert(part="snippet,status", body=body, media_body=media)
        response = request.execute()
        return f"https://www.youtube.com/watch?v={response['id']}"


class FacebookUploader:
    """Uploads videos to a Facebook page and schedules publication."""

    def __init__(self, page_id: str, access_token: str) -> None:
        self.page_id = page_id
        self.access_token = access_token

    def upload_video(self, job: UploadJob) -> str:
        url = f"https://graph-video.facebook.com/v20.0/{self.page_id}/videos"
        data = {
            "access_token": self.access_token,
            "description": job.description,
            "title": job.title,
            "published": "false",
            "scheduled_publish_time": str(_utc_timestamp(job.publish_at)),
        }
        with open(job.video_path, "rb") as video_file:
            files = {"source": video_file}
            response = requests.post(url, data=data, files=files, timeout=120)
        response.raise_for_status()
        payload = response.json()
        return f"https://facebook.com/{payload['id']}"


class InstagramUploader:
    """Publishes videos to Instagram Business accounts using Graph API.

    Note: Instagram's API requires a publicly reachable `video_url`.
    Local files must be hosted first (e.g., S3 + presigned URL).
    """

    def __init__(self, ig_user_id: str, access_token: str, video_base_url: str | None = None) -> None:
        self.ig_user_id = ig_user_id
        self.access_token = access_token
        self.video_base_url = video_base_url.rstrip("/") if video_base_url else None

    def _resolve_video_url(self, video_path: Path) -> str:
        if not self.video_base_url:
            raise ValueError(
                "Instagram upload requires INSTAGRAM_VIDEO_BASE_URL pointing to hosted media."
            )
        return f"{self.video_base_url}/{video_path.name}"

    def upload_video(self, job: UploadJob) -> str:
        video_url = self._resolve_video_url(job.video_path)
        create_url = f"https://graph.facebook.com/v20.0/{self.ig_user_id}/media"
        create_payload = {
            "access_token": self.access_token,
            "media_type": "REELS",
            "video_url": video_url,
            "caption": job.description,
        }
        create_resp = requests.post(create_url, data=create_payload, timeout=60)
        create_resp.raise_for_status()
        creation_id = create_resp.json()["id"]

        publish_url = f"https://graph.facebook.com/v20.0/{self.ig_user_id}/media_publish"
        publish_payload = {
            "access_token": self.access_token,
            "creation_id": creation_id,
        }
        publish_resp = requests.post(publish_url, data=publish_payload, timeout=60)
        publish_resp.raise_for_status()
        media_id = publish_resp.json()["id"]
        return f"https://instagram.com/reel/{media_id}"
