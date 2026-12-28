import logging
import time

import requests

PLAYER_URL = "https://www.nporadio2.nl/api/miniplayer/info"
CHART_SLUG = "top-2000"

# The player feed can switch to a new track slightly later than the now playing API
ATTEMPTS = 3
RETRY_DELAY = 5


def _normalize(text):
    return " ".join((text or "").split()).casefold()


def _find_play(plays, artist, song):
    for play in plays:
        if (_normalize(play.get("artist")) == _normalize(artist)
                and _normalize(play.get("song")) == _normalize(song)):
            return play
    return None


def get_chart_position(artist, song, channel="npo-radio-2"):
    """
    Fetches the Top 2000 position of a track from the NPO Radio 2 player feed.
    
    Args:
        artist (str): The artist name
        song (str): The song title
        channel (str): The radio channel to query (default: "npo-radio-2")
    
    Returns:
        str: The position, or None if the track has no position or it can't be fetched
    """
    try:
        for attempt in range(ATTEMPTS):
            if attempt:
                time.sleep(RETRY_DELAY)
            
            response = requests.get(PLAYER_URL, params={"channel": channel}, timeout=10)
            response.raise_for_status()
            
            play = _find_play(response.json()["data"]["radioTrackPlays"]["data"], artist, song)
            if play:
                chart = play.get("cmsChartEditionPositions")
                # Tracks can also be listed in other NPO charts
                if not chart or chart["cmsChartEditions"]["cmsCharts"]["slug"] != CHART_SLUG:
                    return None
                return chart["position"]
        
        return None
    except Exception as e:
        logging.error(f"Error fetching Top 2000 position: {e}")
        return None
