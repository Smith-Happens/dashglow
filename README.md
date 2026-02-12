# DashGlow

A sleek, self-hosted smart home dashboard designed for always-on displays like tablets, wall-mounted screens, and repurposed monitors. Built with Python/Flask and vanilla JS — no frameworks, no build step, just clone and run.

![DashGlow - Indigo Theme](screenshots/display-indigo.png)

## Features

**Live Data Panels**
- **Weather** — current conditions and temperature via wttr.in (no API key needed)
- **Stock Ticker** — scrolling marquee with real-time prices from Yahoo Finance
- **News Ticker** — scrolling headlines from configurable RSS feeds
- **Google Calendar** — 3-day lookahead with day labels (Today, Tomorrow, Friday...)
- **Home Assistant** — entity states for locks, alarms, climate, sensors
- **Photo Slideshow** — rotating photos with Ken Burns animation and captions

**Customization**
- **3 Color Themes** — Indigo (default), Amber, and Mono
- **Section Toggles** — show/hide any panel or ticker from the admin UI
- **Panel Reordering** — rearrange panels left-to-right via admin controls
- **Per-Section Refresh Intervals** — configure how often each data source updates
- **Fullscreen Mode** — click the clock to go fullscreen on your display

**Admin Panel**
- Web-based config at `/admin` — no config files to edit
- Live preview iframe shows changes in real-time
- Auto-refresh: the display picks up config changes within 30 seconds

## Themes

| Indigo (default) | Amber | Mono |
|---|---|---|
| ![Indigo](screenshots/display-indigo.png) | ![Amber](screenshots/display-amber.png) | ![Mono](screenshots/display-mono.png) |

## Admin Panel

![Admin Panel](screenshots/admin-panel.png)

## Quick Start

```bash
# Clone the repo
git clone https://github.com/Smith-Happens/dashglow.git
cd dashglow

# Set up Python environment
python3 -m venv venv
source venv/bin/activate

# Install dependencies
pip install -r requirements.txt

# Run it
python server.py
```

Open your browser:
- **Dashboard:** http://localhost:5050
- **Admin Panel:** http://localhost:5050/admin

## Configuration

All configuration is done through the admin panel at `/admin`. No need to edit files.

### Weather
Enter your ZIP code. Uses [wttr.in](https://wttr.in) — no API key required.

### Stocks
Add ticker symbols (e.g., MSFT, GOOGL, PLTR). Data from Yahoo Finance.

### News
Add RSS feed URLs. Defaults include TechCrunch, Reuters, and The Verge.

Popular feeds to try:
- Hacker News: `https://hnrss.org/frontpage`
- ArsTechnica: `http://feeds.arstechnica.com/arstechnica/index`
- BBC News: `http://feeds.bbci.co.uk/news/rss.xml`

### Photos
Add direct image URLs. Photos rotate with a Ken Burns zoom effect and a "Photo 1 of N" caption overlay.

### Home Assistant (Optional)
1. Enter your Home Assistant URL (e.g., `http://homeassistant.local:8123`)
2. Create a Long-Lived Access Token in HA: Profile → Security → Long-Lived Access Tokens
3. Paste the token in the admin panel

### Google Calendar (Optional)
1. Go to [Google Cloud Console](https://console.cloud.google.com/)
2. Create a project and enable the Google Calendar API
3. Create OAuth 2.0 credentials (Desktop application)
4. Download `credentials.json` and place it in the project root
5. Install the optional dependencies:
   ```bash
   pip install google-auth google-auth-oauthlib google-auth-httplib2 google-api-python-client
   ```
6. Visit http://localhost:5050/setup-calendar to authorize

### Refresh Intervals
Configure how often each data source refreshes (in seconds) from the admin panel:

| Source | Default | Description |
|---|---|---|
| Weather | 900s (15 min) | Weather conditions |
| Stocks | 60s (1 min) | Stock ticker prices |
| News | 300s (5 min) | RSS feed headlines |
| Calendar | 600s (10 min) | Calendar events |
| Home Assistant | 120s (2 min) | HA entity states |
| Photos | 30s | Photo rotation |

## Display Tips

- **Designed for 1920x440px** — ideal for ultrawide or half-screen displays
- **Click the clock** to enter fullscreen mode
- **Wall tablet?** Set your browser to open on boot pointing at `http://<server-ip>:5050`
- **Raspberry Pi kiosk?** Use Chromium in kiosk mode:
  ```bash
  chromium-browser --kiosk --noerrdialogs http://localhost:5050
  ```

## Auto-Start on Boot (Raspberry Pi)

Create a systemd service:

```bash
sudo nano /etc/systemd/system/dashglow.service
```

```ini
[Unit]
Description=DashGlow Dashboard
After=network.target

[Service]
User=pi
WorkingDirectory=/home/pi/dashglow
ExecStart=/home/pi/dashglow/venv/bin/python server.py
Restart=always

[Install]
WantedBy=multi-user.target
```

```bash
sudo systemctl enable dashglow.service
sudo systemctl start dashglow.service
```

## Project Structure

```
dashglow/
├── server.py              # Flask backend + API routes
├── templates/
│   ├── display.html       # Dashboard display (the main screen)
│   └── admin.html         # Admin configuration panel
├── screenshots/           # README screenshots
├── requirements.txt       # Python dependencies
├── LICENSE                # MIT License
└── README.md
```

## Tech Stack

- **Backend:** Python 3, Flask
- **Frontend:** Vanilla HTML/CSS/JS (zero dependencies, no build step)
- **Data Sources:** wttr.in, Yahoo Finance, RSS/Atom feeds, Google Calendar API, Home Assistant REST API
- **Design:** CSS Grid, CSS custom properties, backdrop-filter, keyframe animations

## Contributing

Contributions welcome! Some ideas:
- More themes
- Additional data panels (Spotify now playing, package tracking, etc.)
- Docker container
- MQTT support
- Multi-display layout profiles

## Troubleshooting

**Stocks showing "--"** — Yahoo Finance API may be rate-limited. Try again in a few minutes.

**Weather unavailable** — Check your ZIP code is valid. wttr.in may be temporarily down.

**Calendar not showing** — Make sure you installed the optional Google packages and completed the OAuth setup at `/setup-calendar`.

**Home Assistant not connecting** — Verify your HA URL is reachable from the machine running DashGlow and that the token is valid.

## License

MIT — see [LICENSE](LICENSE)
