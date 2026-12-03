"""
External API tools and calculators for the Travel Planning Agent.
Provides real-time retrieved data (Weather, Currency, Verified Destination facts)
and exact arithmetic tools for the ReAct agent.
"""

import requests
import math
from typing import Dict, Any, Optional

WMO_WEATHER_CODES = {
    0: "Clear sky",
    1: "Mainly clear",
    2: "Partly cloudy",
    3: "Overcast",
    45: "Fog",
    48: "Depositing rime fog",
    51: "Light drizzle",
    53: "Moderate drizzle",
    55: "Dense drizzle",
    61: "Slight rain",
    63: "Moderate rain",
    65: "Heavy rain",
    71: "Slight snow fall",
    73: "Moderate snow fall",
    75: "Heavy snow fall",
    80: "Slight rain showers",
    81: "Moderate rain showers",
    82: "Violent rain showers",
    95: "Thunderstorm"
}

def get_destination_weather(destination: str) -> Dict[str, Any]:
    """
    Fetch real-time weather and forecast for a destination using Open-Meteo API.
    Distinguished as LIVE RETRIEVED DATA.
    """
    try:
        # Step 1: Geocoding
        geo_url = f"https://geocoding-api.open-meteo.com/v1/search?name={destination}&count=1&language=en&format=json"
        geo_resp = requests.get(geo_url, timeout=6)
        if geo_resp.status_code != 200:
            return {"status": "error", "message": f"Geocoding HTTP {geo_resp.status_code}"}
        
        geo_data = geo_resp.json()
        results = geo_data.get("results")
        if not results:
            return {
                "status": "not_found",
                "destination": destination,
                "is_retrieved_data": True,
                "source": "Open-Meteo Geocoding",
                "message": f"No geo coordinates found for '{destination}'."
            }
        
        place = results[0]
        lat = place.get("latitude")
        lon = place.get("longitude")
        country = place.get("country", "")
        name = place.get("name", destination)
        
        # Step 2: Forecast
        weather_url = (
            f"https://api.open-meteo.com/v1/forecast?"
            f"latitude={lat}&longitude={lon}&current=temperature_2m,relative_humidity_2m,weather_code,wind_speed_10m"
            f"&daily=weather_code,temperature_2m_max,temperature_2m_min&timezone=auto"
        )
        w_resp = requests.get(weather_url, timeout=6)
        if w_resp.status_code != 200:
            return {"status": "error", "message": f"Weather API HTTP {w_resp.status_code}"}
        
        w_data = w_resp.json()
        current = w_data.get("current", {})
        code = current.get("weather_code", 0)
        condition_desc = WMO_WEATHER_CODES.get(code, "Clear / Normal")
        
        daily = w_data.get("daily", {})
        daily_forecast = []
        dates = daily.get("time", [])[:3]
        max_temps = daily.get("temperature_2m_max", [])[:3]
        min_temps = daily.get("temperature_2m_min", [])[:3]
        wcodes = daily.get("weather_code", [])[:3]
        
        for i in range(len(dates)):
            daily_forecast.append({
                "date": dates[i],
                "high_c": max_temps[i] if i < len(max_temps) else None,
                "low_c": min_temps[i] if i < len(min_temps) else None,
                "condition": WMO_WEATHER_CODES.get(wcodes[i], "Fair") if i < len(wcodes) else "Fair"
            })
            
        return {
            "status": "success",
            "is_retrieved_data": True,
            "source": "Open-Meteo Live API",
            "city_resolved": name,
            "country": country,
            "latitude": lat,
            "longitude": lon,
            "current_temp_c": current.get("temperature_2m"),
            "humidity_pct": current.get("relative_humidity_2m"),
            "wind_kmh": current.get("wind_speed_10m"),
            "condition": condition_desc,
            "forecast_3day": daily_forecast
        }
    except Exception as e:
        return {
            "status": "error",
            "is_retrieved_data": False,
            "error_detail": str(e),
            "fallback_note": "Using seasonal climate estimation"
        }

def get_live_currency_rate(base_currency: str = "USD", target_currency: str = "EUR") -> Dict[str, Any]:
    """
    Fetch verified foreign exchange rate using Open Exchange Rates API.
    Distinguished as LIVE RETRIEVED DATA.
    """
    base = base_currency.upper()
    target = target_currency.upper()
    if base == target:
        return {
            "status": "success",
            "is_retrieved_data": True,
            "source": "Direct Match",
            "base": base,
            "target": target,
            "rate": 1.0
        }
    
    try:
        url = f"https://open.er-api.com/v6/latest/{base}"
        resp = requests.get(url, timeout=5)
        if resp.status_code == 200:
            data = resp.json()
            rates = data.get("rates", {})
            rate = rates.get(target)
            if rate:
                return {
                    "status": "success",
                    "is_retrieved_data": True,
                    "source": "Open Exchange Rates API (Live)",
                    "base": base,
                    "target": target,
                    "rate": float(rate),
                    "last_updated": data.get("time_last_update_utc", "Recent")
                }
    except Exception as e:
        pass
    
    # Heuristic fallback rates for common currencies
    fallback_rates = {
        ("USD", "EUR"): 0.92,
        ("EUR", "USD"): 1.09,
        ("USD", "GBP"): 0.79,
        ("USD", "INR"): 86.5,
        ("USD", "JPY"): 153.0,
        ("EUR", "INR"): 94.0,
        ("USD", "AUD"): 1.54,
        ("USD", "CAD"): 1.39,
        ("USD", "SGD"): 1.34,
        ("USD", "AED"): 3.67,
    }
    rate = fallback_rates.get((base, target), 1.0)
    return {
        "status": "fallback",
        "is_retrieved_data": False,
        "source": "Internal Financial Matrix Fallback",
        "base": base,
        "target": target,
        "rate": rate
    }

def get_destination_verified_info(destination: str) -> Dict[str, Any]:
    """
    Fetch verified geographical & encyclopedic facts from Wikipedia API.
    Distinguished as LIVE RETRIEVED DATA.
    """
    try:
        # Format destination query
        query = destination.strip().replace(" ", "_")
        url = f"https://en.wikipedia.org/api/rest_v1/page/summary/{query}"
        headers = {"User-Agent": "AI-Travel-Planner-LangGraph/1.0 (travel@agent.local)"}
        resp = requests.get(url, headers=headers, timeout=6)
        if resp.status_code == 200:
            data = resp.json()
            extract = data.get("extract", "")
            title = data.get("title", destination)
            coordinates = data.get("coordinates", {})
            thumbnail = data.get("thumbnail", {}).get("source", "")
            return {
                "status": "success",
                "is_retrieved_data": True,
                "source": "Wikipedia Official REST API",
                "title": title,
                "summary": extract[:400] + ("..." if len(extract) > 400 else ""),
                "coordinates": coordinates,
                "thumbnail_url": thumbnail
            }
    except Exception:
        pass
        
    return {
        "status": "fallback",
        "is_retrieved_data": False,
        "source": "AI Knowledge Repository",
        "title": destination,
        "summary": f"{destination} is a renowned travel destination featuring diverse cultural, scenic, and culinary highlights."
    }

def calculate_precise_budget(
    accommodation_per_night: float,
    nights: int,
    daily_transit_per_person: float,
    airport_transfer: float,
    daily_food_per_person: float,
    attractions_per_person: float,
    num_travelers: int,
    user_budget: float,
    buffer_percentage: float = 0.08
) -> Dict[str, Any]:
    """
    Exact mathematical calculator for budget estimation and feasibility analysis.
    Eliminates LLM arithmetic errors.
    """
    # Rooms needed: assume 2 travelers per room for adults/group
    rooms = max(1, math.ceil(num_travelers / 2))
    accommodation_total = round(accommodation_per_night * nights * rooms, 2)
    
    transit_total = round((daily_transit_per_person * nights * num_travelers) + (airport_transfer * rooms), 2)
    food_total = round(daily_food_per_person * (nights + 1) * num_travelers, 2)
    attractions_total = round(attractions_per_person * num_travelers, 2)
    
    subtotal = accommodation_total + transit_total + food_total + attractions_total
    miscellaneous_buffer = round(subtotal * buffer_percentage, 2)
    total_estimated_cost = round(subtotal + miscellaneous_buffer, 2)
    
    variance = round(user_budget - total_estimated_cost, 2)
    is_within_budget = variance >= 0
    utilization_pct = round((total_estimated_cost / user_budget) * 100, 1) if user_budget > 0 else 0
    
    suggestions = []
    if not is_within_budget:
        deficit = abs(variance)
        suggestions.append(f"Projected over budget by {deficit:,.2f}. Consider opting for budget transit passes or 3-star boutique stays.")
        if accommodation_total > (user_budget * 0.45):
            suggestions.append("Accommodation accounts for >45% of your total budget. Switching lodging tier will save substantial funds.")
    elif utilization_pct < 75:
        surplus = variance
        suggestions.append(f"Excellent budget headroom of {surplus:,.2f} remaining. You can upgrade dining experiences or add premium guided excursions.")
    else:
        suggestions.append(f"Budget is well-calibrated ({utilization_pct}% utilized) with an 8% safety cushion included.")
        
    return {
        "accommodation_total": accommodation_total,
        "transport_total": transit_total,
        "food_total": food_total,
        "attractions_total": attractions_total,
        "miscellaneous_buffer": miscellaneous_buffer,
        "total_estimated_cost": total_estimated_cost,
        "user_budget": user_budget,
        "variance": variance,
        "is_within_budget": is_within_budget,
        "budget_utilization_pct": utilization_pct,
        "optimization_suggestions": suggestions
    }
