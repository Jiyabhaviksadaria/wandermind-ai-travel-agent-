from langchain.tools import tool

@tool
def calculate_budget(flight_cost: float, hotel_cost_per_night: float, num_nights: int, food_daily_budget: float = 1000) -> str:
    """
    Calculates the total estimated budget for the trip.
    """
    total_hotel = hotel_cost_per_night * num_nights
    total_food = food_daily_budget * (num_nights + 1)
    total_budget = flight_cost + total_hotel + total_food
    
    breakdown = (
        f"Budget Breakdown:\n"
        f"- Flights: ₹{flight_cost}\n"
        f"- Hotel ({num_nights} nights): ₹{total_hotel}\n"
        f"- Food & Local Transport: ₹{total_food}\n"
        f"-------------------------------------\n"
        f"Total Estimated Cost: ₹{total_budget}"
    )
    return breakdown
