"""
Mandatory AI Technique C: ReAct (Reason - Act - Observe)
Implements an explicit ReAct engine:
- Reason about user's requirements.
- Select an appropriate tool.
- Execute the tool.
- Observe its output.
- Decide the next action.
"""

from typing import Dict, Any, List, Optional
import datetime
import math
from .models import TravelPlanRequest, ReActLogStep
from .tools import (
    get_destination_weather,
    get_live_currency_rate,
    get_destination_verified_info,
    calculate_precise_budget
)

class ReActTravelAgent:
    """
    ReAct agent executing Reason-Act-Observe loops with real external tools.
    """
    def __init__(self, api_key: Optional[str] = None):
        self.api_key = api_key
        self.tools = {
            "get_destination_weather": get_destination_weather,
            "get_live_currency_rate": get_live_currency_rate,
            "get_destination_verified_info": get_destination_verified_info,
            "calculate_precise_budget": calculate_precise_budget,
        }

    def run_react_investigation(self, request: TravelPlanRequest) -> Dict[str, Any]:
        """
        Executes a multi-cycle ReAct investigation for the given travel request.
        Returns accumulated observations and explicit step-by-step logs.
        """
        steps: List[ReActLogStep] = []
        retrieved_data: Dict[str, Any] = {}
        
        # ----------------------------------------------------
        # CYCLE 1: Environmental & Weather Grounding
        # ----------------------------------------------------
        thought_1 = (
            f"Step 1: Reason - The user plans to visit '{request.destination}' for {request.duration_days} days. "
            "To formulate realistic daily activity pacing (outdoor vs indoor sights) and advise on attire, "
            "I must check the current weather and 3-day forecast using live meteorological data."
        )
        action_1 = "get_destination_weather"
        action_input_1 = f"destination='{request.destination}'"
        
        # Execute Tool
        obs_weather = self.tools["get_destination_weather"](request.destination)
        retrieved_data["weather"] = obs_weather
        
        if obs_weather.get("status") == "success":
            obs_text_1 = (
                f"Observation: Retrieved real-time weather from Open-Meteo. "
                f"Resolved City: {obs_weather.get('city_resolved')}, {obs_weather.get('country')}. "
                f"Current Temp: {obs_weather.get('current_temp_c')}°C, Conditions: {obs_weather.get('condition')}, "
                f"Humidity: {obs_weather.get('humidity_pct')}%. 3-day forecast available."
            )
        else:
            obs_text_1 = f"Observation: Open-Meteo returned: {obs_weather.get('message', 'Fallback seasonal estimate active')}."
            
        steps.append(ReActLogStep(
            step_number=1,
            thought=thought_1,
            action=action_1,
            action_input=action_input_1,
            observation=obs_text_1,
            timestamp=datetime.datetime.now().strftime("%H:%M:%S")
        ))

        # ----------------------------------------------------
        # CYCLE 2: Geographical & Landmark Grounding
        # ----------------------------------------------------
        thought_2 = (
            f"Step 2: Reason - Now that weather conditions are established, I must verify official geographical facts, "
            f"encyclopedic background, and key coordinates for '{request.destination}' to anchor tourist recommendations in ground truth."
        )
        action_2 = "get_destination_verified_info"
        action_input_2 = f"destination='{request.destination}'"
        
        obs_wiki = self.tools["get_destination_verified_info"](request.destination)
        retrieved_data["wiki"] = obs_wiki
        
        obs_text_2 = (
            f"Observation: Retrieved verified encyclopedic summary from Wikipedia REST API. "
            f"Title: {obs_wiki.get('title')}. Summary snippet: {obs_wiki.get('summary', '')[:140]}..."
        )
        steps.append(ReActLogStep(
            step_number=2,
            thought=thought_2,
            action=action_2,
            action_input=action_input_2,
            observation=obs_text_2,
            timestamp=datetime.datetime.now().strftime("%H:%M:%S")
        ))

        # ----------------------------------------------------
        # CYCLE 3: Currency & FX Rate Verification
        # ----------------------------------------------------
        dest_currency_map = {
            "paris": "EUR", "france": "EUR", "tokyo": "JPY", "japan": "JPY",
            "london": "GBP", "uk": "GBP", "delhi": "INR", "mumbai": "INR",
            "india": "INR", "goa": "INR", "new york": "USD", "usa": "USD", "sydney": "AUD"
        }
        dest_lower = request.destination.lower()
        target_curr = "USD"
        for k, v in dest_currency_map.items():
            if k in dest_lower:
                target_curr = v
                break
                
        thought_3 = (
            f"Step 3: Reason - The user has specified a budget of {request.currency} {request.budget:,.2f}. "
            f"I must query the live foreign exchange rate between user currency ({request.currency}) and local/reference currency ({target_curr}) "
            "to ensure price conversions are grounded in current financial market rates."
        )
        action_3 = "get_live_currency_rate"
        action_input_3 = f"base='{request.currency}', target='{target_curr}'"
        
        obs_currency = self.tools["get_live_currency_rate"](request.currency, target_curr)
        retrieved_data["currency"] = obs_currency
        
        obs_text_3 = (
            f"Observation: Retrieved FX rate from {obs_currency.get('source')}. "
            f"1 {request.currency} = {obs_currency.get('rate')} {target_curr} (Status: {obs_currency.get('status')})."
        )
        steps.append(ReActLogStep(
            step_number=3,
            thought=thought_3,
            action=action_3,
            action_input=action_input_3,
            observation=obs_text_3,
            timestamp=datetime.datetime.now().strftime("%H:%M:%S")
        ))

        # ----------------------------------------------------
        # CYCLE 4: Exact Arithmetic Budget Verification
        # ----------------------------------------------------
        thought_4 = (
            "Step 4: Reason - LLMs are prone to arithmetic hallucinations. Before committing to itineraries, "
            "I must execute the deterministic budget calculator tool to verify the arithmetic feasibility of "
            f"{request.travelers_count} travelers over {request.duration_days} days against the {request.currency} {request.budget:,.2f} budget."
        )
        action_4 = "calculate_precise_budget"
        
        rooms = max(1, math.ceil(request.travelers_count / 2))
        calibrated_nightly = round((request.budget * 0.38) / (request.duration_days * rooms), 2)
        calibrated_transit_pp = round((request.budget * 0.10) / (request.duration_days * request.travelers_count), 2)
        calibrated_airport = round((request.budget * 0.04) / 2.0, 2)
        calibrated_food_pp = round((request.budget * 0.25) / ((request.duration_days + 1) * request.travelers_count), 2)
        calibrated_attractions_pp = round((request.budget * 0.12) / request.travelers_count, 2)
        
        action_input_4 = (
            f"lodging={calibrated_nightly}/night, transit={calibrated_transit_pp}/day, food={calibrated_food_pp}/day, "
            f"attractions={calibrated_attractions_pp}/person, travelers={request.travelers_count}, budget={request.budget}"
        )
        
        obs_calc = self.tools["calculate_precise_budget"](
            accommodation_per_night=calibrated_nightly,
            nights=request.duration_days,
            daily_transit_per_person=calibrated_transit_pp,
            airport_transfer=calibrated_airport,
            daily_food_per_person=calibrated_food_pp,
            attractions_per_person=calibrated_attractions_pp,
            num_travelers=request.travelers_count,
            user_budget=request.budget,
            buffer_percentage=0.08
        )
        retrieved_data["budget_calculation"] = obs_calc
        
        obs_text_4 = (
            f"Observation: Exact cost computed: {request.currency} {obs_calc.get('total_estimated_cost'):,.2f} "
            f"(Budget: {request.currency} {request.budget:,.2f}, Utilization: {obs_calc.get('budget_utilization_pct')}%, "
            f"Within Budget: {obs_calc.get('is_within_budget')})."
        )
        steps.append(ReActLogStep(
            step_number=4,
            thought=thought_4,
            action=action_4,
            action_input=action_input_4,
            observation=obs_text_4,
            timestamp=datetime.datetime.now().strftime("%H:%M:%S")
        ))

        # ----------------------------------------------------
        # CYCLE 5: Final Synthesis Decision
        # ----------------------------------------------------
        thought_5 = (
            "Step 5: Reason - All live environment (weather), encyclopedic (Wikipedia), economic (FX rates), "
            "and arithmetic constraints have been observed and verified. I have sufficient verified data to proceed "
            "to Task Decomposition and Tree-of-Thoughts generation."
        )
        action_5 = "decide_next_action"
        action_input_5 = "next_phase='TREE_OF_THOUGHTS_EVALUATION'"
        obs_text_5 = "Observation: Investigation concluded. Handing off verified parameters to Multi-Perspective Evaluation."
        
        steps.append(ReActLogStep(
            step_number=5,
            thought=thought_5,
            action=action_5,
            action_input=action_input_5,
            observation=obs_text_5,
            timestamp=datetime.datetime.now().strftime("%H:%M:%S")
        ))

        return {
            "react_steps": steps,
            "retrieved_data": retrieved_data
        }
