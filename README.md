# City Temperature Miner

A Telegraph Miner for the WEATHER_CHECK_TEMPERATURE intent. It returns the
current temperature in degrees Celsius for a city or latitude,longitude.

Live example:
https://weather-miner.onrender.com/temperature?location=Ibadan

## Run locally
    pip install -r requirements.txt
    uvicorn main:app --reload

## Data and limits
- - Data from Open-Meteo, with MET Norway (api.met.no) as a backup.
- An ambiguous city name may match the wrong place.
- The free host may respond slowly after being idle.
