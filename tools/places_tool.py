import json
import os
from langchain.tools import tool

DATA_FILE = os.path.join(os.path.dirname(__file__), "..", "data", "places.json")

@tool
def discover_places(city: str) -> str:
    """
    Discovers popular places/attractions in a specific city.
    """
    try:
        with open(DATA_FILE, "r") as f:
            places = json.load(f)
        
        results = [p for p in places if p["city"].lower() == city.lower()]
        
        if not results:
            return f"No attractions found in {city}."
        
        # Sort by rating
        results.sort(key=lambda x: x["rating"], reverse=True)
        
        output = []
        for p in results:
            output.append(f"{p['name']} ({p['type']}, Rating: {p['rating']})")
            
        return "\n".join(output)
    except Exception as e:
        return f"Error searching places: {str(e)}"
