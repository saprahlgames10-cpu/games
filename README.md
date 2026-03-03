# Jarvis-like Python AI Agent

This project gives you a Python AI agent that can:

1. Access your folders and list files.
2. Answer general questions like a personal assistant.
3. Upload videos to YouTube, Facebook, and Instagram.
4. Schedule uploads at a specific date/time.

## Quick start

```bash
python -m venv .venv
source .venv/bin/activate
pip install -r requirements.txt
cp .env.example .env
```

Fill `.env` with your API keys and platform credentials.

## Commands

### Ask anything

```bash
python -m jarvis_agent ask "Explain black holes in simple words"
```

### Access your folders

```bash
python -m jarvis_agent files --folder /home/you/Videos
```

### Upload immediately

```bash
python -m jarvis_agent upload-now \
  --platform youtube \
  --file-path /home/you/Videos/demo.mp4 \
  --title "Demo" \
  --description "Uploaded by Jarvis"
```

### Schedule upload

```bash
python -m jarvis_agent schedule-upload \
  --platform facebook \
  --file-path /home/you/Videos/demo.mp4 \
  --title "Demo" \
  --description "Scheduled upload" \
  --publish-at 2026-12-05T19:30:00 \
  --timezone-name Asia/Karachi
```

The scheduler stays alive in the foreground and executes jobs at scheduled time.

## Notes for each platform

- **YouTube**: Uses OAuth flow and stores token in `YOUTUBE_TOKEN_FILE`.
- **Facebook**: Uses Graph API page video endpoint with scheduled publish time.
- **Instagram**: Graph API requires a **public URL** for video media. Local files must be hosted (for example S3/CDN) and mapped through `INSTAGRAM_VIDEO_BASE_URL`.

## Security

- Never commit `.env`.
- Keep page/user tokens private.
- Rotate compromised credentials immediately.
