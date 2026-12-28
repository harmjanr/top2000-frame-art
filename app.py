import logging
import time
import os
from now_playing import get_now_playing
from chart_position import get_chart_position
from track_cover import get_track_cover
from image_generator import create_now_playing_image
from samsung_frame_upload import upload_to_samsung_frame, check_artmode

# Configuration - read from environment variables (set by Home Assistant addon)
TV_IP = os.getenv("TV_IP")
CHECK_INTERVAL = int(os.getenv("CHECK_INTERVAL", "10"))
CHANNEL = "npo-radio-2"  # Fixed to NPO Radio 2

# Only log problems, so the addon log stays empty while everything works
logging.basicConfig(level=logging.WARNING, format="[%(asctime)s] %(levelname)s: %(message)s", datefmt="%H:%M:%S")

if __name__ == "__main__":
    last_playing_id = None
    
    while True:
        try:
            result = get_now_playing(channel=CHANNEL)
            
            # Only process if it's a new track
            if result.id != last_playing_id:
                # Check if TV is in art mode before processing
                if not check_artmode(TV_IP):
                    last_playing_id = result.id
                    continue
                
                # Use cover_url from API if available, otherwise search for it
                cover_url = result.cover_url
                if not cover_url:
                    cover_url = get_track_cover(result.artist, result.song)
                
                position = get_chart_position(result.artist, result.song, channel=CHANNEL)
                
                # Generate the composite image (without a cover only the background is shown)
                output_path = create_now_playing_image(result.artist, result.song, cover_url, position=position)
                
                # Upload to Samsung Frame TV
                upload_to_samsung_frame(TV_IP, output_path)
                last_playing_id = result.id
        except KeyboardInterrupt:
            break
        except Exception as e:
            logging.error(f"Error: {e}")
        
        time.sleep(CHECK_INTERVAL)
