#!/usr/bin/env python3
"""
HBOS Quadrant — Official Meta Graph API v27.0 Facebook Reels Uploader ($0.00)
Reads user token strictly from C:/Users/ipane/.hbos_secrets/meta_token.txt (R30=0).
Fetches the Page Access Token for Guía Hoy (1378792438655305) dynamically.
Uploads a local MP4 as a Facebook Reel via the 3-step Reels Publishing API.
"""
import argparse
import os
import sys
import json
import urllib.request
import urllib.parse
import urllib.error

SECRETS_FILE = r"C:\Users\ipane\.hbos_secrets\meta_token.txt"
DEFAULT_PAGE_ID = "1378792438655305"
GRAPH_VERSION = "v27.0"


def load_user_token():
    if not os.path.exists(SECRETS_FILE):
        raise FileNotFoundError(f"Missing secure token file: {SECRETS_FILE}")
    with open(SECRETS_FILE, "r", encoding="utf-8") as f:
        tok = f.read().strip()
    if not tok:
        raise ValueError("meta_token.txt is empty")
    return tok


def get_page_access_token(user_token, page_id):
    url = (
        f"https://graph.facebook.com/{GRAPH_VERSION}/me/accounts"
        f"?fields=id,name,access_token&access_token={urllib.parse.quote(user_token)}"
    )
    with urllib.request.urlopen(url, timeout=30) as resp:
        data = json.loads(resp.read().decode("utf-8"))
    for page in data.get("data", []):
        if page.get("id") == page_id and page.get("access_token"):
            return page["access_token"], page.get("name", page_id)
    raise RuntimeError(f"Page {page_id} not found in /me/accounts")


def post_json(url, payload):
    body = urllib.parse.urlencode(payload).encode("utf-8")
    req = urllib.request.Request(url, data=body, method="POST")
    with urllib.request.urlopen(req, timeout=60) as resp:
        return json.loads(resp.read().decode("utf-8"))


def upload_reel(page_id, page_token, video_path, description):
    file_size = os.path.getsize(video_path)
    if file_size <= 0:
        raise ValueError(f"Video file is empty: {video_path}")

    # Step 1: Initialize upload session
    start_url = f"https://graph.facebook.com/{GRAPH_VERSION}/{page_id}/video_reels"
    start_resp = post_json(
        start_url,
        {"upload_phase": "start", "access_token": page_token},
    )
    video_id = start_resp.get("video_id")
    upload_url = start_resp.get("upload_url")
    if not video_id or not upload_url:
        raise RuntimeError(f"Unexpected start response: {start_resp}")
    print(f"FB_START_OK=True VIDEO_ID={video_id}")

    # Step 2: Upload binary MP4 to rupload endpoint
    with open(video_path, "rb") as f:
        video_bytes = f.read()

    req = urllib.request.Request(
        upload_url,
        data=video_bytes,
        method="POST",
        headers={
            "Authorization": f"OAuth {page_token}",
            "offset": "0",
            "file_size": str(file_size),
            "Content-Type": "application/octet-stream",
        },
    )
    with urllib.request.urlopen(req, timeout=300) as resp:
        up_resp = json.loads(resp.read().decode("utf-8"))
    if not up_resp.get("success", False):
        raise RuntimeError(f"Upload step failed: {up_resp}")
    print("FB_BINARY_UPLOAD_OK=True")

    # Step 3: Publish Reel
    finish_resp = post_json(
        start_url,
        {
            "access_token": page_token,
            "video_id": video_id,
            "upload_phase": "finish",
            "video_state": "PUBLISHED",
            "description": description,
        },
    )
    print(f"FB_FINISH_OK={finish_resp.get('success', False)} VIDEO_ID={video_id}")
    print(f"FB_LIVE_URL=https://www.facebook.com/reel/{video_id}")
    return video_id


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("--video", required=True)
    parser.add_argument("--description", required=True)
    parser.add_argument("--page-id", default=DEFAULT_PAGE_ID)
    args = parser.parse_args()

    user_token = load_user_token()
    page_token, page_name = get_page_access_token(user_token, args.page_id)
    print(f"FB_PAGE_OK=True PAGE_NAME={page_name} PAGE_ID={args.page_id}")
    upload_reel(args.page_id, page_token, args.video, args.description)


if __name__ == "__main__":
    try:
        main()
    except urllib.error.HTTPError as e:
        err_body = e.read().decode("utf-8", errors="replace")
        print(f"FB_HTTP_ERROR={e.code} BODY={err_body[:400]}", file=sys.stderr)
        sys.exit(1)
    except Exception as e:
        print(f"FB_ERROR={e}", file=sys.stderr)
        sys.exit(1)
