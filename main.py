import requests
from fastapi import FastAPI, HTTPException

app = FastAPI()

def find_place(location):
    parts = [p.strip() for p in location.split(",")]

    # Coordinates such as "7.38,3.95" can be used directly
    if len(parts) == 2:
        try:
            return float(parts[0]), float(parts[1]), location
        except ValueError:
            pass  # not numbers, so it is a name like "Ibadan, Nigeria"

    # Otherwise, look up the place name
    geo = requests.get(
        "https://geocoding-api.open-meteo.com/v1/search",
        params={"name": parts[0], "count": 10}, timeout=15).json()
    results = geo.get("results")
    if not results:
        raise HTTPException(404, "Location not found")

    # If a country was given, prefer the match in that country
    place = results[0]
    if len(parts) > 1:
        for r in results:
            if r.get("country", "").lower() == parts[-1].lower():
                place = r
                break
    return place["latitude"], place["longitude"], place["name"]

@app.get("/temperature")
def temperature(location: str):
    lat, lon, name = find_place(location)
    weather = requests.get(
        "https://api.open-meteo.com/v1/forecast",
        params={"latitude": lat, "longitude": lon,
                "current": "temperature_2m"}, timeout=15).json()
    return {"location": name,
            "temperature_c": weather["current"]["temperature_2m"],
            "time_utc": weather["current"]["time"],
            "source": "Open-Meteo"}