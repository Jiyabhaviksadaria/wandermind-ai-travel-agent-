import os
from dotenv import load_dotenv
from langchain_groq import ChatGroq
from langgraph.prebuilt import create_react_agent
from tools.flight_tool import search_flights
from tools.hotel_tool import recommend_hotels
from tools.places_tool import discover_places
from tools.weather_tool import get_weather_forecast
from tools.budget_tool import calculate_budget

try:
    import groq
except ImportError:  # pragma: no cover - groq is installed via langchain-groq
    groq = None

# Load environment variables
load_dotenv()

DEFAULT_GROQ_MODEL = "openai/gpt-oss-120b"
FALLBACK_GROQ_MODEL = "openai/gpt-oss-20b"


class TravelAgentError(RuntimeError):
    """Raised when the travel agent fails due to configuration or Groq API errors."""


def format_groq_error(exc: Exception, model_name: str | None = None) -> str:
    """Return a clear, actionable error message for Groq and agent failures."""
    model_label = model_name or os.getenv("GROQ_MODEL", DEFAULT_GROQ_MODEL)
    msg = str(exc)
    lower_msg = msg.lower()

    if groq is not None:
        if isinstance(exc, groq.NotFoundError):
            return (
                f"Groq model '{model_label}' was not found or is not accessible with your account "
                f"(404 model_not_found). Verify supported models at https://console.groq.com/docs/models. Details: {msg}"
            )
        if isinstance(exc, groq.AuthenticationError):
            return (
                "Groq authentication failed (401). Please verify that GROQ_API_KEY in your .env file is valid."
            )
        if isinstance(exc, groq.RateLimitError):
            return (
                f"Groq rate limit exceeded (429) for model '{model_label}'. "
                f"Please wait a moment and try again. Details: {msg}"
            )
        if isinstance(exc, groq.APIConnectionError):
            return (
                f"Unable to connect to the Groq API. Please check your network connection. Details: {msg}"
            )
        if isinstance(exc, groq.APIError):
            return f"Groq API error for model '{model_label}': {msg}"

    if "model_not_found" in lower_msg or ("404" in lower_msg and "model" in lower_msg):
        return (
            f"Groq model '{model_label}' was not found or is not accessible with your account. "
            f"Verify supported models at https://console.groq.com/docs/models. Details: {msg}"
        )
    if "401" in lower_msg or "invalid api key" in lower_msg or "authentication" in lower_msg:
        return "Groq authentication failed. Please verify that GROQ_API_KEY in your .env file is valid."
    if "429" in lower_msg or "rate limit" in lower_msg:
        return f"Groq rate limit exceeded for model '{model_label}'. Please try again shortly. Details: {msg}"

    return f"Travel agent execution failed: {msg}"


def get_travel_agent(model_name: str | None = None):
    api_key = os.getenv("GROQ_API_KEY")
    if not api_key:
        raise TravelAgentError(
            "GROQ_API_KEY is not set. Please add GROQ_API_KEY to your .env file."
        )

    selected_model = (
        model_name
        or os.getenv("GROQ_MODEL", DEFAULT_GROQ_MODEL)
    ).strip() or DEFAULT_GROQ_MODEL

    # Initialize the LLM (Using Groq for speed and reliability)
    llm = ChatGroq(
        model=selected_model,
        api_key=api_key,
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


def run_travel_agent(query: str, model_name: str | None = None) -> str:
    """Run the travel agent with structured Groq error handling and rate-limit fallback."""
    primary_model = (
        model_name
        or os.getenv("GROQ_MODEL", DEFAULT_GROQ_MODEL)
    ).strip() or DEFAULT_GROQ_MODEL
    fallback_model = os.getenv("GROQ_FALLBACK_MODEL", FALLBACK_GROQ_MODEL).strip()

    try:
        agent = get_travel_agent(model_name=primary_model)
        response = agent.invoke({"messages": [("user", query)]})
        return response["messages"][-1].content
    except TravelAgentError:
        raise
    except Exception as exc:
        is_rate_limit = (
            (groq is not None and isinstance(exc, groq.RateLimitError))
            or "429" in str(exc)
            or "rate limit" in str(exc).lower()
        )
        if is_rate_limit and fallback_model and fallback_model != primary_model:
            try:
                fallback_agent = get_travel_agent(model_name=fallback_model)
                response = fallback_agent.invoke({"messages": [("user", query)]})
                return response["messages"][-1].content
            except Exception as fallback_exc:
                raise TravelAgentError(
                    format_groq_error(fallback_exc, fallback_model)
                ) from fallback_exc

        raise TravelAgentError(format_groq_error(exc, primary_model)) from exc


if __name__ == "__main__":
    # Test run
    try:
        result = run_travel_agent("Plan a 3-day trip from Delhi to Goa.")
        print(result.encode("ascii", errors="replace").decode("ascii"))
    except Exception as e:
        print(f"Error: {e}")
