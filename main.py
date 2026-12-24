import requests
from fastapi import FastAPI, HTTPException

app = FastAPI()

# MET Norway asks every app to say who it is
HEADERS = {"User-Agent": "weather-miner github.com/olaelijah/weather-miner"}

def find_place(location):
    parts = [p.strip() for p in location.split(",")]
    if len(parts) == 2:
        try:
            return float(parts[0]), float(parts[1]), location
        except ValueError:
            pass
    geo = requests.get(
        "https://geocoding-api.open-meteo.com/v1/search",
        params={"name": parts[0], "count": 10}, timeout=15).json()
    results = geo.get("results")
    if not results:
        raise HTTPException(404, "Location not found")
    place = results[0]
    if len(parts) > 1:
        for r in results:
            if r.get("country", "").lower() == parts[-1].lower():
                place = r
                break
    return place["latitude"], place["longitude"], place["name"]

def from_open_meteo(lat, lon):
    data = requests.get(
        "https://api.open-meteo.com/v1/forecast",
        params={"latitude": lat, "longitude": lon,
                "current": "temperature_2m"}, timeout=8).json()
    current = data["current"]
    return current["temperature_2m"], current["time"], "Open-Meteo"

def from_met_norway(lat, lon):
    data = requests.get(
        "https://api.met.no/weatherapi/locationforecast/2.0/compact",
        params={"lat": round(lat, 4), "lon": round(lon, 4)},
        headers=HEADERS, timeout=8).json()
    now = data["properties"]["timeseries"][0]
    temp = now["data"]["instant"]["details"]["air_temperature"]
    return temp, now["time"], "MET Norway"

@app.get("/temperature")
def temperature(location: str):
    lat, lon, name = find_place(location)
    for source in (from_open_meteo, from_met_norway):
        try:
            temp, time, source_name = source(lat, lon)
            return {"location": name, "temperature_c": temp,
                    "time_utc": time, "source": source_name}
        except Exception as error:
            print(source.__name__, "failed:", repr(error))
    raise HTTPException(502, "Weather sources unavailable")