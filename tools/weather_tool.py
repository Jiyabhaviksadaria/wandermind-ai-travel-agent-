import requests
from langchain.tools import tool

CITY_COORDINATES = {
    "Goa": {"lat": 15.2993, "lon": 74.1240},
    "Delhi": {"lat": 28.6139, "lon": 77.2090},
    "Mumbai": {"lat": 19.0760, "lon": 72.8777},
    "Bangalore": {"lat": 12.9716, "lon": 77.5946},
}

@tool
def get_weather_forecast(city: str) -> str:
    """
    Fetches the 7-day weather forecast for a given city using Open-Meteo API.
    """
    coords = CITY_COORDINATES.get(city)
    if not coords:
        return f"Weather data not available for {city}. Please try Goa, Delhi, Mumbai, or Bangalore."
    
    url = f"https://api.open-meteo.com/v1/forecast?latitude={coords['lat']}&longitude={coords['lon']}&daily=temperature_2m_max,weathercode&timezone=auto"
    
    try:
        response = requests.get(url)
        response.raise_for_status()
        data = response.json()
        
        daily = data.get("daily", {})
        times = daily.get("time", [])
        max_temps = daily.get("temperature_2m_max", [])
        
        forecast = []
        for i in range(min(3, len(times))):  # Show 3 days
            forecast.append(f"Day {i+1} ({times[i]}): {max_temps[i]}°C")
        
        return "Weather Forecast:\n" + "\n".join(forecast)
    except Exception as e:
        return f"Error fetching weather: {str(e)}"
