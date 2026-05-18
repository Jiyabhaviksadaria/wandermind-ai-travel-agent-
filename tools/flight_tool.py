import json
import os
from langchain.tools import tool

DATA_FILE = os.path.join(os.path.dirname(__file__), "..", "data", "flights.json")

@tool
def search_flights(origin: str, destination: str) -> str:
    """
    Searches for flights between an origin and destination from the local database.
    """
    try:
        with open(DATA_FILE, "r") as f:
            flights = json.load(f)
        
        results = [f for f in flights if f["origin"].lower() == origin.lower() and f["destination"].lower() == destination.lower()]
        
        if not results:
            return f"No flights found from {origin} to {destination} in our database."
        
        # Sort by price (cheapest first)
        results.sort(key=lambda x: x["price"])
        
        output = []
        for f in results:
            output.append(f"{f['airline']} (₹{f['price']}) - Departs {f['departure']}, Arrives {f['arrival']}")
            
        return "\n".join(output)
    except Exception as e:
        return f"Error searching flights: {str(e)}"
