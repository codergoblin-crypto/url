import argparse
import json
import os
import sys
import urllib.parse
import urllib.request
import webbrowser
from datetime import timedelta


API_BASE = "https://www.googleapis.com/youtube/v3"
LONG_VIDEO_MINUTES = 20


def get_json(endpoint, params):
    url = f"{API_BASE}/{endpoint}?{urllib.parse.urlencode(params)}"
    with urllib.request.urlopen(url, timeout=20) as response:
        return json.loads(response.read().decode("utf-8"))


def parse_iso8601_duration(value):
    if not value.startswith("PT"):
        return timedelta()

    value = value[2:]
    hours = minutes = seconds = 0
    number = ""

    for char in value:
        if char.isdigit():
            number += char
            continue

        amount = int(number or 0)
        number = ""

        if char == "H":
            hours = amount
        elif char == "M":
            minutes = amount
        elif char == "S":
            seconds = amount

    return timedelta(hours=hours, minutes=minutes, seconds=seconds)


def fetch_most_popular_videos(api_key, region_code, max_results):
    return get_json(
        "videos",
        {
            "part": "snippet,contentDetails,statistics",
            "chart": "mostPopular",
            "regionCode": region_code,
            "maxResults": max_results,
            "key": api_key,
        },
    ).get("items", [])


def find_top_long_video(videos, min_minutes):
    minimum_duration = timedelta(minutes=min_minutes)

    for video in videos:
        duration = parse_iso8601_duration(video["contentDetails"]["duration"])
        if duration >= minimum_duration:
            return video, duration

    return None, None


def main():
    api_key = "PASTE_YOUR_YOUTUBE_API_KEY_HERE"
    region = "IN"
    min_minutes = 20
    max_results = 50

    if api_key == "PASTE_YOUR_YOUTUBE_API_KEY_HERE":
        print("Please paste your YouTube API key into the api_key variable.")
        return

    try:
        videos = fetch_most_popular_videos(api_key, region, max_results)
    except urllib.error.HTTPError as error:
        print(f"YouTube API request failed with HTTP {error.code}.")
        print(error.read().decode("utf-8", errors="replace"))
        return
    except urllib.error.URLError as error:
        print(f"Could not reach YouTube API: {error.reason}")
        return

    video, duration = find_top_long_video(videos, min_minutes)

    if not video:
        print("No long trending video was found.")
        return

    video_id = video["id"]
    snippet = video["snippet"]
    statistics = video.get("statistics", {})
    url = f"https://www.youtube.com/watch?v={video_id}"

    print(f"Title: {snippet['title']}")
    print(f"Channel: {snippet['channelTitle']}")
    print(f"Duration: {duration}")
    print(f"Views: {int(statistics.get('viewCount', 0)):,}")
    print(f"URL: {url}")

    webbrowser.open(url)


main()