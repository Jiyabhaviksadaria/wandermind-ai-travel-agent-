import json
import os
from langchain.tools import tool

DATA_FILE = os.path.join(os.path.dirname(__file__), "..", "data", "hotels.json")

@tool
def recommend_hotels(city: str, min_rating: int = 3) -> str:
    """
    Recommends hotels in a specific city with a minimum rating.
    """
    try:
        with open(DATA_FILE, "r") as f:
            hotels = json.load(f)
        
        results = [h for h in hotels if h["city"].lower() == city.lower() and h["rating"] >= min_rating]
        
        if not results:
            return f"No hotels found in {city} with rating >= {min_rating}."
        
        # Sort by rating (highest first)
        results.sort(key=lambda x: x["rating"], reverse=True)
        
        output = []
        for h in results:
            output.append(f"{h['name']} (₹{h['price_per_night']}/night, {h['rating']}-star, {h['type']})")
            
        return "\n".join(output)
    except Exception as e:
        return f"Error searching hotels: {str(e)}"
