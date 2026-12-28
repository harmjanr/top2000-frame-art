import logging
import time
import unicodedata

import requests

PLAYER_URL = "https://www.nporadio2.nl/api/miniplayer/info"
CHART_SLUG = "top-2000"

# The player feed can switch to a new track later than the now playing API
ATTEMPTS = 7
RETRY_DELAY = 5


def _normalize(text):
    """Reduces text to lowercase letters and digits, without accents."""
    decomposed = unicodedata.normalize("NFKD", text or "")
    return "".join(char for char in decomposed if char.isalnum()).casefold()


def _is_same_play(play, track):
    if play.get("id") == track.id or play.get("from") == track.from_time:
        return True
    return (_normalize(play.get("artist")) == _normalize(track.artist)
            and _normalize(play.get("song")) == _normalize(track.song))


def _fetch_plays(channel):
    # NPO caches this feed for 30 seconds, the timestamp makes sure we get the current track
    params = {"channel": channel, "_": int(time.time() * 1000)}
    response = requests.get(PLAYER_URL, params=params, timeout=10)
    response.raise_for_status()
    return response.json()["data"]["radioTrackPlays"]["data"]


def get_chart_position(track, channel="npo-radio-2"):
    """
    Fetches the Top 2000 position of a track from the NPO Radio 2 player feed.
    
    Args:
        track (NowPlaying): The track to look up
        channel (str): The radio channel to query (default: "npo-radio-2")
    
    Returns:
        str: The position, or None if the track has no position or it can't be fetched
    """
    problem = None
    for attempt in range(ATTEMPTS):
        if attempt:
            time.sleep(RETRY_DELAY)
        
        try:
            for play in _fetch_plays(channel):
                if _is_same_play(play, track):
                    chart = play.get("cmsChartEditionPositions")
                    # Tracks can also be listed in other NPO charts
                    if not chart or chart["cmsChartEditions"]["cmsCharts"]["slug"] != CHART_SLUG:
                        return None
                    return chart["position"]
            problem = "track not in the player feed"
        except Exception as e:
            problem = e
    
    logging.error(f"No Top 2000 position for {track.artist} - {track.song}: {problem}")
    return None
