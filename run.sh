#!/usr/bin/with-contenv bashio

# Read configuration from Home Assistant
export TV_IP=$(bashio::config 'tv_ip')
export CHECK_INTERVAL=$(bashio::config 'check_interval')
export LASTFM_API_KEY=$(bashio::config 'lastfm_api_key')

# Run the Python application
python3 /app/app.py
