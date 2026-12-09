from datetime import datetime
from pathlib import Path
from zoneinfo import ZoneInfo

import httpx


DOCUMENTS_DIR = (
  Path(__file__).resolve().parent / "documents"  
).resolve()

def read_file(filename: str) -> str:
    """read a txt filebfrom document"""
    file_path = (DOCUMENTS_DIR / filename). resolve()
    # Only allow files inside documents/
    if not file_path.is_relative_to(DOCUMENTS_DIR):
        return "Error: Access denied."
    # Only allow text and Markdown files
    if file_path.suffix. lower() not in {".txt", ".md"}: 
        return "Error: Unsupported file type."
    if not file_path.is_file():
        return f"Error: File '{filename}' not found."
    
    try:
        content =file_path. read_text (encoding="utf-8")
        # Keep the example within a small context budget
        if len (content) > 6000:
            return "Error: File is too large to read."
        return content
    except (OSError, UnicodeError) as e:
        return f"Error reading file: {e}"





def get_current_time() -> str:
    """Get the current date and time in Paris."""
    return datetime.now(ZoneInfo("Europe/Paris")).strftime("%Y-%m-%d %H:%M:%S")


def _get_json(url: str, params: dict) -> dict:
    response = httpx.get(url, params=params, timeout=10)
    response.raise_for_status()
    return response.json()


def get_weather(city: str) -> dict:
    """Get the current weather for a given city (Open-Meteo, no API key needed)."""
    geo_api = "https://geocoding-api.open-meteo.com/v1/search"
    weather_api = "https://api.open-meteo.com/v1/forecast"

    try:
        geo = _get_json(geo_api, {"name": city, "count": 1, "format": "json"})
        results = geo.get("results")
        if not results:
            return {"error": f"City not found: {city}"}
        place = results[0]

        data = _get_json(
            weather_api,
            {
                "latitude": place["latitude"],
                "longitude": place["longitude"],
                "current": "temperature_2m,apparent_temperature,relative_humidity_2m,"
                "wind_speed_10m,weather_code",
                "timezone": "auto",
            },
        )
    except (httpx.HTTPError, ValueError) as e:
        return {"error": f"Could not fetch the weather for {city}: {e}"}

    return {
        "city": place["name"],
        "country": place.get("country"),
        "current": data["current"],
        "units": data["current_units"],
    }




if __name__ == "__main__":
    print(get_current_time())
    print(get_weather("Paris"))
