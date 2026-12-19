# Weather-Aware Truck Routing — Spotter Assessment

React + Vite frontend and **Django** backend (as requested in the assessment; no database required).

## Features
- Origin, destination, departure date/time, load weight, checkpoint spacing (10/25/50 miles)
- Up to 3 driving alternatives from the public OSRM API (some pairs return fewer distinct alternatives; the UI states this)
- Geocoding via OpenStreetMap Nominatim
- Weather via Open-Meteo at each checkpoint's estimated arrival time
- Exact wind/rain/snow thresholds and load rules from the assessment PDF
- Recommendation order: fewest No-Travel miles, fewest Severe miles, fewest High miles, lowest average risk, then shortest travel time
- Leaflet/OpenStreetMap map with all routes, checkpoint markers/popups, route summaries and checkpoint table
- Weather heatmap circles along route corridors with a 0–48 hour forecast slider
- Long routes cap checkpoints at 48 per route for API/performance; effective spacing is shown on each route card

## Run locally
Backend:
```bash
cd backend
python3 -m venv .venv
source .venv/bin/activate
pip install -r requirements.txt
python manage.py test
python manage.py runserver 127.0.0.1:8000
```
Frontend (new terminal):
```bash
cd frontend
npm install
npm run dev
```
Open http://127.0.0.1:5173

Production build check: `cd frontend && npm run build`

## API
`POST /api/plan/` JSON:
```json
{"origin":"Chicago, IL","destination":"St. Louis, MO","departure":"2026-12-16T14:00:00Z","load_lb":35000,"spacing_miles":25}
```

## Notes / limitations
- Public OSRM/Nominatim/Open-Meteo endpoints are used; no API keys. Respect their usage policies in production and consider self-hosting/paid providers.
- Weather is hourly forecast data; checkpoint ETA is proportional to route distance/duration.
- Open-Meteo is requested with `precipitation_unit=inch` and `wind_speed_unit=mph`, so rain and snowfall are already in inches/hour and wind is in mph; no further unit conversion is applied.
- This is an assessment prototype, not a safety-critical dispatch system.

## Deployment (free tiers)
Backend on Render (Web Service, root directory `backend`):
- Build command: `pip install -r requirements.txt && python manage.py collectstatic --noinput`
- Start command: `gunicorn config.wsgi:application --bind 0.0.0.0:$PORT`
- Env vars: `DJANGO_SECRET_KEY`, `DJANGO_DEBUG=0`, `ALLOWED_HOSTS`, `CORS_ALLOWED_ORIGINS` (see `backend/.env.example`).

Frontend on Vercel (root directory `frontend`, framework Vite):
- Build command: `npm run build`, output directory: `dist`
- Env var: `VITE_API_BASE_URL=https://<your-render-service>.onrender.com` (no trailing slash; see `frontend/.env.example`).
