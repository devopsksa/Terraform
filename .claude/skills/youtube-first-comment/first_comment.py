#!/usr/bin/env python3
"""Post the channel's first comment on one of its own YouTube videos.

Usage: first_comment.py VIDEO_ID "TEXT"   |   first_comment.py --selftest
Env: YT_CLIENT_ID, YT_CLIENT_SECRET, YT_REFRESH_TOKEN
"""
import json
import os
import sys
import urllib.error
import urllib.parse
import urllib.request

API = "https://www.googleapis.com/youtube/v3/"


def http(url, data=None, headers={}):
    try:
        with urllib.request.urlopen(urllib.request.Request(url, data, headers), timeout=30) as r:
            return json.load(r)
    except urllib.error.HTTPError as e:
        sys.exit(f"Google API {e.code}: {e.read().decode(errors='replace')}")


def connect():
    keys = ("client_id", "client_secret", "refresh_token")
    env = {k: os.environ.get("YT_" + k.upper()) for k in keys}
    if not all(env.values()):
        sys.exit("Fehlt: " + ", ".join("YT_" + k.upper() for k, v in env.items() if not v))
    body = urllib.parse.urlencode({**env, "grant_type": "refresh_token"}).encode()
    auth = {"Authorization": "Bearer " + http("https://oauth2.googleapis.com/token", body)["access_token"]}

    def api(path, params, body=None):
        headers = {**auth, "Content-Type": "application/json"}
        return http(f"{API}{path}?{urllib.parse.urlencode(params)}",
                    json.dumps(body).encode() if body else None, headers)

    return api


def post(api, video_id, text):
    videos = api("videos", {"part": "snippet,status", "id": video_id})["items"]
    if not videos:
        sys.exit("Video nicht gefunden: " + video_id)
    channel = videos[0]["snippet"]["channelId"]
    if channel not in [c["id"] for c in api("channels", {"part": "id", "mine": "true"}).get("items", [])]:
        sys.exit("Video gehört nicht zum angemeldeten Kanal.")
    if videos[0]["status"]["privacyStatus"] == "private":
        sys.exit("Video ist noch privat: erst nach der Veröffentlichung kommentieren.")
    page = {"part": "snippet", "videoId": video_id, "maxResults": 100}
    while True:  # never post twice: look for a comment of the channel first
        found = api("commentThreads", page)
        for item in found.get("items", []):
            top = item["snippet"]["topLevelComment"]["snippet"]
            if top.get("authorChannelId", {}).get("value") == channel:
                return "Schon vorhanden, nichts gepostet: " + top["textDisplay"]
        if "nextPageToken" not in found:
            break
        page["pageToken"] = found["nextPageToken"]
    new = api("commentThreads", {"part": "snippet"}, {"snippet": {
        "videoId": video_id, "topLevelComment": {"snippet": {"textOriginal": text}}}})
    return f"Gepostet: https://www.youtube.com/watch?v={video_id}&lc={new['id']}"


def selftest():
    sent = []

    def fake(comments, privacy="public"):
        def api(path, params, body=None):
            if body:
                sent.append(body)
                return {"id": "c1"}
            if path == "videos":
                return {"items": [{"snippet": {"channelId": "me"}, "status": {"privacyStatus": privacy}}]}
            if path == "channels":
                return {"items": [{"id": "me"}]}
            return {"items": comments}
        return api

    mine = {"snippet": {"topLevelComment": {"snippet": {"authorChannelId": {"value": "me"}, "textDisplay": "x"}}}}
    assert post(fake([]), "v", "hi").startswith("Gepostet") and len(sent) == 1
    assert post(fake([mine]), "v", "hi").startswith("Schon") and len(sent) == 1
    try:
        post(fake([], "private"), "v", "hi")
        raise AssertionError("private video accepted")
    except SystemExit:
        assert len(sent) == 1
    print("selftest ok")


if __name__ == "__main__":
    if sys.argv[1:] == ["--selftest"]:
        selftest()
    elif len(sys.argv) == 3 and sys.argv[2].strip():
        print(post(connect(), sys.argv[1], sys.argv[2]))
    else:
        sys.exit(__doc__)
