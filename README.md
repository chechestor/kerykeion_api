# Kerykeion Microservice (FastAPI)

This project is a scaffolded microservice that wraps the **Kerykeion** astrology library with a simple HTTP API.
It provides three example endpoints:

- `POST /api/natal` — calculate natal chart
- `POST /api/transits` — calculate transits (compare a date to natal)
- `POST /api/synastry` — calculate synastry between two charts

The project is organized into modules so you can extend it easily:

```
kerykeion-microservice/
├─ app/
│  ├─ main.py                # FastAPI app entrypoint
│  ├─ api/
│  │  └─ endpoints.py        # API endpoints
│  ├─ core/
│  │  └─ config.py          # settings
│  ├─ services/
│  │  └─ astro_service.py   # wrapper for kerykeion
│  ├─ schemas/
│  │  └─ models.py          # Pydantic models
│  └─ utils/
│     └─ serializer.py
├─ Dockerfile
├─ docker-compose.yml
├─ requirements.txt
└─ README.md
```

## How to run (one command)

Build and start the service with Docker Compose:

```bash
docker compose up --build -d
```

This will:
- build the Docker image
- start the container `kerykeion-service`
- expose the API at `http://localhost:8000`

To see logs:
```bash
docker compose logs -f
```

To stop and remove containers:
```bash
docker compose down
```

## API examples

### Natal
```bash
curl -X POST http://localhost:8000/api/natal \
  -H "Content-Type: application/json" \
  -d '{
    "date": "1990-05-10",
    "time": "14:30",
    "lat": 55.7558,
    "lng": 37.6173,
    "tz": 3
  }'
```

### Transits
```bash
curl -X POST http://localhost:8000/api/transits \
  -H "Content-Type: application/json" \
  -d '{
    "date": "2025-12-06",
    "time": "12:00",
    "lat": 55.7558,
    "lng": 37.6173,
    "tz": 3,
    "natal": {"date": "1990-05-10", "time": "14:30", "lat": 55.7558, "lng": 37.6173}
  }'
```

### Synastry
```bash
curl -X POST http://localhost:8000/api/synastry \
  -H "Content-Type: application/json" \
  -d '{
    "chart1": {"date":"1990-05-10","time":"14:30","lat":55.7558,"lng":37.6173},
    "chart2": {"date":"1992-08-01","time":"09:00","lat":40.7128,"lng":-74.0060}
  }'
```

## Notes for extending to real Kerykeion calculations
- The current `app/services/astro_service.py` attempts to import `kerykeion`. If the library is not installed, it falls back to mocked responses so the API remains usable for development and testing.
- To enable real calculations:
  1. Install the `kerykeion` package (it is already listed in `requirements.txt` but installing inside Docker will attempt to fetch it).
  2. Edit `AstroService` methods (`calc_natal`, `calc_transits`, `calc_synastry`) and map the real kerykeion objects into JSON-serializable dicts (use `app/utils/serializer.py`).
  3. Optionally add caching (Redis), authentication, rate limiting, and persistent logging.

## One-command updates
If you change the code locally and want to rebuild and run again:
```bash
docker compose up --build -d
```
This rebuilds the image and restarts containers.

## Environment variables
See `.env.example` for default env values.

## Troubleshooting
- If the container fails because `kerykeion` wheel isn't available on your platform, either:
  - remove `kerykeion` from `requirements.txt` to keep using mocked responses, or
  - install system dependencies required by kerykeion before `pip install`, depending on kerykeion documentation.

## License & Attribution
This scaffold is provided as a starting point. Adapt and extend as needed.
