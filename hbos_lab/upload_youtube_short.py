r"""
Official YouTube Data API v3 uploader for HBOS Quadrant ($0, R30=0).
- Reads OAuth client_secrets.json from local non-repo config.
- Stores token in C:\Users\ipane\.hbos_secrets\yt_token.json (outside Git & Drive).
- Sets containsSyntheticMedia=True (AI-info ON).
- Prints exact live public URL: https://www.youtube.com/shorts/<VIDEO_ID>
"""
import argparse
import os
from pathlib import Path
from google.auth.transport.requests import Request
from google.oauth2.credentials import Credentials
from google_auth_oauthlib.flow import InstalledAppFlow
from googleapiclient.discovery import build
from googleapiclient.http import MediaFileUpload

SCOPES = ["https://www.googleapis.com/auth/youtube.upload"]
DEFAULT_CLIENT_SECRETS = Path(r"C:\Users\ipane\.hbos_secrets\client_secrets_hbos.json")
TOKEN_DIR = Path(r"C:\Users\ipane\.hbos_secrets")
TOKEN_PATH = TOKEN_DIR / "yt_token.json"

def get_service():
    TOKEN_DIR.mkdir(parents=True, exist_ok=True)
    creds = None
    if TOKEN_PATH.exists():
        creds = Credentials.from_authorized_user_file(str(TOKEN_PATH), SCOPES)
    if not creds or not creds.valid:
        if creds and creds.expired and creds.refresh_token:
            creds.refresh(Request())
        else:
            import subprocess
            import webbrowser

            class Profile22Browser(webbrowser.BaseBrowser):
                def open(self, url, new=0, autoraise=True):
                    chrome = r"C:\Program Files\Google\Chrome\Application\chrome.exe"
                    subprocess.Popen([chrome, "--profile-directory=Profile 22", url])
                    print("OPENED_IN_PROFILE_22=True", flush=True)
                    return True

            webbrowser.register("profile22", None, Profile22Browser())
            flow = InstalledAppFlow.from_client_secrets_file(str(DEFAULT_CLIENT_SECRETS), SCOPES)
            creds = flow.run_local_server(port=0, open_browser=True, browser="profile22")
        TOKEN_PATH.write_text(creds.to_json(), encoding="utf-8")
    return build("youtube", "v3", credentials=creds)

def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--video", required=True)
    ap.add_argument("--title", required=True)
    ap.add_argument("--description", required=True)
    ap.add_argument("--tags", default="Shorts,GoogleDeepMind,InteligenciaArtificial,AgentesIA,Ciberseguridad,GuiaHoy")
    ap.add_argument("--privacy", default="public")
    args = ap.parse_args()

    yt = get_service()
    body = {
        "snippet": {
            "title": args.title[:100],
            "description": args.description,
            "tags": [t.strip() for t in args.tags.split(",") if t.strip()],
            "categoryId": "28",
        },
        "status": {
            "privacyStatus": args.privacy,
            "selfDeclaredMadeForKids": False,
            "containsSyntheticMedia": True,
        },
    }
    media = MediaFileUpload(args.video, chunksize=-1, resumable=True, mimetype="video/mp4")
    req = yt.videos().insert(part="snippet,status", body=body, media_body=media)
    resp = None
    while resp is None:
        _, resp = req.next_chunk()
    vid = resp["id"]
    print(f"YT_LIVE_URL=https://www.youtube.com/shorts/{vid}")

if __name__ == "__main__":
    main()
