import logging
import requests
import os

# Last.fm API key - read from environment variable (set by Home Assistant addon)
LASTFM_API_KEY = os.getenv("LASTFM_API_KEY")


def get_track_cover(artist, track):
    """
    Fetches the album cover URL from Last.fm API.
    
    Args:
        artist (str): The artist name
        track (str): The track/song name
    
    Returns:
        str: URL of the extralarge album cover image, or None if not found
    """
    try:
        # Query Last.fm API for track info
        url = "http://ws.audioscrobbler.com/2.0/"
        params = {
            "method": "track.getInfo",
            "api_key": LASTFM_API_KEY,
            "artist": artist,
            "track": track,
            "format": "json"
        }
        
        response = requests.get(url, params=params)
        response.raise_for_status()
        data = response.json()
        
        # Check if track info exists
        if "track" not in data:
            return None
        
        # Extract album and images
        track_data = data["track"]
        if "album" not in track_data:
            return None
        
        album_data = track_data["album"]
        if "image" not in album_data or len(album_data["image"]) == 0:
            return None
        
        # Find the extralarge image
        for img in album_data["image"]:
            if img["size"] == "extralarge":
                image_url = img["#text"]
                if image_url:
                    return image_url
        
        return None
        
    except Exception as e:
        logging.error(f"Error fetching album cover: {e}")
        return None
