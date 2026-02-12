from flask import Flask, render_template, jsonify, request
from flask_cors import CORS
import feedparser
import requests
from datetime import datetime, timedelta
import json
import os
import pickle

try:
    from google.oauth2.credentials import Credentials
    from google_auth_oauthlib.flow import InstalledAppFlow
    from google.auth.transport.requests import Request
    from googleapiclient.discovery import build
    GOOGLE_CALENDAR_AVAILABLE = True
except ImportError:
    GOOGLE_CALENDAR_AVAILABLE = False
    print("Google Calendar packages not installed - calendar features disabled")
    print("To enable: pip install google-auth google-auth-oauthlib google-auth-httplib2 google-api-python-client")

app = Flask(__name__)
CORS(app)

# Configuration file
CONFIG_FILE = 'config.json'

# Google Calendar settings
SCOPES = ['https://www.googleapis.com/auth/calendar.readonly']

def load_config():
    """Load configuration from file"""
    if os.path.exists(CONFIG_FILE):
        with open(CONFIG_FILE, 'r') as f:
            return json.load(f)
    return {
        'stock_tickers': ['MSFT', 'GOOGL', 'PLTR'],
        'zip_code': '22304',
        'rss_feeds': [
            'https://techcrunch.com/feed/',
            'https://www.reuters.com/rssFeed/technologyNews',
            'https://www.theverge.com/rss/index.xml'
        ],
        'home_assistant_url': '',
        'home_assistant_token': '',
        'photo_urls': [],
        'sections': {
            'photos': True,
            'news': True,
            'stocks': True,
            'calendar': True,
            'home_assistant': True
        },
        'refresh_intervals': {
            'weather': 900,
            'stocks': 60,
            'news': 300,
            'calendar': 600,
            'home_assistant': 120,
            'photos': 30
        },
        'panel_order': ['photos', 'calendar', 'home_assistant'],
        'theme': 'indigo'
    }

def save_config(config):
    """Save configuration to file"""
    with open(CONFIG_FILE, 'w') as f:
        json.dump(config, indent=2, fp=f)

@app.route('/')
def index():
    """Serve the display dashboard"""
    return render_template('display.html')

@app.route('/admin')
def admin():
    """Serve the admin panel"""
    return render_template('admin.html')

@app.route('/api/config', methods=['GET', 'POST'])
def config():
    """Get or update configuration"""
    if request.method == 'POST':
        config_data = request.json
        save_config(config_data)
        return jsonify({'success': True})
    else:
        return jsonify(load_config())

@app.route('/api/weather')
def get_weather():
    """Get weather data from weather API"""
    config = load_config()
    zip_code = config.get('zip_code', '22304')
    
    try:
        # Using OpenWeatherMap API (you'll need to get a free API key)
        # For now, using wttr.in which doesn't require API key
        url = f'https://wttr.in/{zip_code}?format=j1'
        response = requests.get(url, timeout=5)
        data = response.json()
        
        current = data['current_condition'][0]
        
        # Map weather codes to emojis
        weather_icons = {
            'Sunny': '☀️',
            'Clear': '🌙',
            'Partly cloudy': '⛅',
            'Cloudy': '☁️',
            'Overcast': '☁️',
            'Mist': '🌫️',
            'Fog': '🌫️',
            'Light rain': '🌧️',
            'Rain': '🌧️',
            'Heavy rain': '⛈️',
            'Snow': '❄️',
            'Thunderstorm': '⛈️'
        }
        
        weather_desc = current['weatherDesc'][0]['value']
        icon = weather_icons.get(weather_desc, '🌤️')
        
        return jsonify({
            'location': f'ZIP {zip_code}',
            'condition': weather_desc,
            'temp': current['temp_F'],
            'icon': icon
        })
    except Exception as e:
        print(f"Weather error: {e}")
        return jsonify({
            'location': f'ZIP {zip_code}',
            'condition': 'Unavailable',
            'temp': '--',
            'icon': '🌤️'
        })

@app.route('/api/stocks')
def get_stocks():
    """Get stock data"""
    config = load_config()
    tickers = config.get('stock_tickers', ['MSFT'])
    
    stocks = []
    
    for ticker in tickers:
        try:
            # Using Yahoo Finance alternative API
            url = f'https://query1.finance.yahoo.com/v8/finance/chart/{ticker}'
            response = requests.get(url, timeout=5)
            data = response.json()
            
            if 'chart' in data and 'result' in data['chart'] and len(data['chart']['result']) > 0:
                result = data['chart']['result'][0]
                meta = result['meta']
                
                current_price = meta.get('regularMarketPrice', 0)
                prev_close = meta.get('chartPreviousClose', current_price)
                
                change = current_price - prev_close
                percent_change = (change / prev_close * 100) if prev_close else 0
                
                stocks.append({
                    'symbol': ticker,
                    'price': f"{current_price:.2f}",
                    'change': f"{change:+.2f}",
                    'percent': f"{percent_change:+.2f}"
                })
        except Exception as e:
            print(f"Stock error for {ticker}: {e}")
            stocks.append({
                'symbol': ticker,
                'price': '--',
                'change': '+0.00',
                'percent': '+0.00'
            })
    
    return jsonify(stocks)

@app.route('/api/news')
def get_news():
    """Get news from RSS feeds"""
    config = load_config()
    feeds = config.get('rss_feeds', [])
    
    news_items = []
    
    for feed_url in feeds:
        try:
            feed = feedparser.parse(feed_url)
            
            # Get source name from feed title
            source = feed.feed.get('title', 'Unknown')
            
            # Get first 2 entries from each feed
            for entry in feed.entries[:2]:
                published = entry.get('published_parsed', None)
                if published:
                    pub_time = datetime(*published[:6])
                    time_diff = datetime.now() - pub_time
                    
                    if time_diff.days > 0:
                        time_ago = f"{time_diff.days}d"
                    elif time_diff.seconds // 3600 > 0:
                        time_ago = f"{time_diff.seconds // 3600}h"
                    else:
                        time_ago = f"{time_diff.seconds // 60}m"
                else:
                    time_ago = "recent"
                
                news_items.append({
                    'source': source.split('-')[0].strip().upper()[:15],
                    'time': time_ago,
                    'headline': entry.title[:100]
                })
        except Exception as e:
            print(f"RSS error for {feed_url}: {e}")
    
    # Sort by time and return top 4
    return jsonify(news_items[:4])

@app.route('/api/calendar')
def get_calendar():
    """Get calendar events from Google Calendar"""
    if not GOOGLE_CALENDAR_AVAILABLE:
        return jsonify([])

    try:
        creds = None

        # Load credentials
        if os.path.exists('token.pickle'):
            with open('token.pickle', 'rb') as token:
                creds = pickle.load(token)

        # If no valid credentials, return empty
        if not creds or not creds.valid:
            if creds and creds.expired and creds.refresh_token:
                creds.refresh(Request())
                with open('token.pickle', 'wb') as token:
                    pickle.dump(creds, token)
            else:
                return jsonify([])

        # Get calendar events
        service = build('calendar', 'v3', credentials=creds)

        # Get events for next 3 days
        now = datetime.utcnow()
        today_start = now.replace(hour=0, minute=0, second=0, microsecond=0).isoformat() + 'Z'
        three_days_end = (now + timedelta(days=3)).replace(hour=23, minute=59, second=59, microsecond=0).isoformat() + 'Z'

        events_result = service.events().list(
            calendarId='primary',
            timeMin=today_start,
            timeMax=three_days_end,
            maxResults=8,
            singleEvents=True,
            orderBy='startTime'
        ).execute()

        events = events_result.get('items', [])
        today_date = now.date()

        calendar_events = []
        for event in events:
            start = event['start'].get('dateTime', event['start'].get('date'))

            # Parse time and compute day label
            if 'T' in start:
                event_time = datetime.fromisoformat(start.replace('Z', '+00:00'))
                time_str = event_time.strftime('%I:%M %p')
                event_date = event_time.date()
            else:
                event_date = datetime.fromisoformat(start).date()
                time_str = 'All day'

            delta_days = (event_date - today_date).days
            if delta_days == 0:
                day_label = 'Today'
            elif delta_days == 1:
                day_label = 'Tomorrow'
            else:
                day_label = event_date.strftime('%A')

            calendar_events.append({
                'time': time_str,
                'day': day_label,
                'title': event.get('summary', 'No title'),
                'location': event.get('location', 'No location')
            })

        return jsonify(calendar_events)

    except Exception as e:
        print(f"Calendar error: {e}")
        return jsonify([])

@app.route('/api/home-assistant')
def get_home_assistant():
    """Get Home Assistant states"""
    config = load_config()
    ha_url = config.get('home_assistant_url', '')
    ha_token = config.get('home_assistant_token', '')
    
    if not ha_url or not ha_token:
        return jsonify([])
    
    try:
        headers = {
            'Authorization': f'Bearer {ha_token}',
            'Content-Type': 'application/json'
        }
        
        response = requests.get(f'{ha_url}/api/states', headers=headers, timeout=5)
        states = response.json()
        
        # Filter for important entities (customize as needed)
        important_entities = []
        
        for state in states:
            entity_id = state['entity_id']
            
            # Customize which entities to show
            if any(domain in entity_id for domain in ['alarm_control_panel', 'lock', 'climate', 'sensor']):
                important_entities.append({
                    'name': state['attributes'].get('friendly_name', entity_id),
                    'icon': '🏠',  # You can map entity types to icons
                    'state': state['state'],
                    'status': 'ok' if state['state'] in ['on', 'armed_away', 'locked'] else 'alert'
                })
        
        return jsonify(important_entities[:5])
        
    except Exception as e:
        print(f"Home Assistant error: {e}")
        return jsonify([])

@app.route('/api/photos')
def get_photos():
    """Get photo URLs"""
    config = load_config()
    photos = config.get('photo_urls', [
        'https://images.unsplash.com/photo-1506905925346-21bda4d32df4?w=800&h=600&fit=crop',
        'https://images.unsplash.com/photo-1501594907352-04cda38ebc29?w=800&h=600&fit=crop'
    ])
    return jsonify(photos)

@app.route('/setup-calendar')
def setup_calendar():
    """Initialize Google Calendar OAuth flow"""
    if not GOOGLE_CALENDAR_AVAILABLE:
        return "Google Calendar packages not installed. Run: pip install google-auth google-auth-oauthlib google-auth-httplib2 google-api-python-client"

    if os.path.exists('credentials.json'):
        flow = InstalledAppFlow.from_client_secrets_file(
            'credentials.json', SCOPES)
        creds = flow.run_local_server(port=8080)

        with open('token.pickle', 'wb') as token:
            pickle.dump(creds, token)

        return "Calendar connected! You can close this window."
    else:
        return "Please add credentials.json file first. See README for instructions."

if __name__ == '__main__':
    port = int(os.environ.get('PORT', 5050))
    print(f"\n  Dashboard:  http://localhost:{port}/")
    print(f"  Admin:      http://localhost:{port}/admin\n")
    app.run(host='0.0.0.0', port=port, debug=True)
