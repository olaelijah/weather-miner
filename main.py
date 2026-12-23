import requests
from fastapi import FastAPI, HTTPException

app = FastAPI()

@app.get("/temperature")
def temperature(city: str):
    # Step 1: turn the city name into map coordinates
    geo = requests.get(
        "https://geocoding-api.open-meteo.com/v1/search",
        params={"name": city, "count": 1}, timeout=15).json()
    if not geo.get("results"):
        raise HTTPException(404, "City not found")
    place = geo["results"][0]

    # Step 2: ask for the temperature at those coordinates
    weather = requests.get(
        "https://api.open-meteo.com/v1/forecast",
        params={"latitude": place["latitude"],
                "longitude": place["longitude"],
                "current": "temperature_2m"}, timeout=15).json()

    # Step 3: send back a clear answer
    return {"city": place["name"],
            "country": place.get("country"),
            "temperature_c": weather["current"]["temperature_2m"],
            "time_utc": weather["current"]["time"],
            "source": "Open-Meteo"}