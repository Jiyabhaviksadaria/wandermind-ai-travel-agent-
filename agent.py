import os
from dotenv import load_dotenv
from langchain_groq import ChatGroq
from langgraph.prebuilt import create_react_agent
from tools.flight_tool import search_flights
from tools.hotel_tool import recommend_hotels
from tools.places_tool import discover_places
from tools.weather_tool import get_weather_forecast
from tools.budget_tool import calculate_budget

# Load environment variables
load_dotenv()

def get_travel_agent():
    # Initialize the LLM (Using Groq for speed and reliability)
    llm = ChatGroq(
        model="llama-3.3-70b-versatile",
        api_key=os.getenv("GROQ_API_KEY"),
        temperature=0.2
    )

    # Define tools
    tools = [
        search_flights,
        recommend_hotels,
        discover_places,
        get_weather_forecast,
        calculate_budget
    ]

    # Create the system prompt
    system_message = """You are a professional AI Travel Assistant. Your goal is to help users plan their trips by providing detailed itineraries, flight options, hotel recommendations, and budget estimations.
    
    Always follow these steps:
    1. Search for flights from the origin to the destination.
    2. Find hotels in the destination city.
    3. Discover popular places to visit in the destination.
    4. Get the weather forecast for the destination.
    5. Calculate the total budget based on the selected flight, hotel (for the duration), and daily expenses.
    
    Provide the final answer in a clear, structured format:
    - Trip Summary
    - Flight Options
    - Hotel Recommendation
    - Day-wise Itinerary
    - Weather Forecast
    - Budget Breakdown
    - Reasoning (Why you chose these options)
    """

    # Create the agent
    agent = create_react_agent(llm, tools, prompt=system_message)
    
    return agent

if __name__ == "__main__":
    # Test run
    agent = get_travel_agent()
    response = agent.invoke({"messages": [("user", "Plan a 3-day trip from Delhi to Goa.")]})
    print(response["messages"][-1].content)
