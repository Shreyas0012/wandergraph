"""
Dynamic Itinerary Modification Module
Allows users to modify:
- Budget
- Destination
- Travel duration
- Interests
- Accommodation preference

Updates the itinerary and recalculates all expenses dynamically with delta telemetry.
"""

from typing import Dict, Any, List, Optional
from .models import TravelPlanRequest, TravelPlanState
from .tools import calculate_precise_budget
from .tree_of_thoughts import generate_tot_alternatives, evaluate_and_select_best_tot_branch
from .task_decomposition import (
    task_2_attraction_discovery,
    task_3_accommodation_recommendation,
    task_4_transportation_planning,
    task_5_expense_estimation,
    task_6_itinerary_generation
)
from .react_agent import ReActTravelAgent

def apply_dynamic_modification(
    state: TravelPlanState,
    new_budget: Optional[float] = None,
    new_destination: Optional[str] = None,
    new_duration_days: Optional[int] = None,
    new_interests: Optional[List[str]] = None,
    new_accommodation_tier: Optional[str] = None,
    api_key: Optional[str] = None
) -> Dict[str, Any]:
    """
    Dynamically modifies the active travel plan, recalculates expenses, updates itineraries,
    and returns delta telemetry.
    """
    old_req = state.get("request")
    if not old_req:
        return {"status": "error", "message": "No existing plan to modify."}

    # Prepare updated request
    updated_req = TravelPlanRequest(
        destination=new_destination if new_destination else old_req.destination,
        budget=new_budget if new_budget is not None else old_req.budget,
        currency=old_req.currency,
        duration_days=new_duration_days if new_duration_days is not None else old_req.duration_days,
        travelers_count=old_req.travelers_count,
        interests=new_interests if new_interests is not None else old_req.interests,
        accommodation_tier=new_accommodation_tier if new_accommodation_tier else old_req.accommodation_tier,
        pace_preference=old_req.pace_preference
    )

    changes_applied = []
    dest_changed = updated_req.destination.strip().lower() != old_req.destination.strip().lower()
    budget_changed = updated_req.budget != old_req.budget
    duration_changed = updated_req.duration_days != old_req.duration_days
    tier_changed = updated_req.accommodation_tier != old_req.accommodation_tier
    interests_changed = set(updated_req.interests) != set(old_req.interests)

    if dest_changed:
        changes_applied.append(f"Destination changed from '{old_req.destination}' to '{updated_req.destination}'")
    if budget_changed:
        changes_applied.append(f"Budget adjusted from {old_req.currency} {old_req.budget:,.2f} to {updated_req.currency} {updated_req.budget:,.2f}")
    if duration_changed:
        changes_applied.append(f"Duration changed from {old_req.duration_days} days to {updated_req.duration_days} days")
    if tier_changed:
        changes_applied.append(f"Lodging preference adjusted from '{old_req.accommodation_tier}' to '{updated_req.accommodation_tier}'")
    if interests_changed:
        changes_applied.append(f"Interests updated to: {', '.join(updated_req.interests) if updated_req.interests else 'General'}")

    # If destination changed, we must re-run ReAct investigation for live weather & destination facts
    retrieved_data = state.get("retrieved_data", {})
    react_steps = state.get("react_steps", [])
    if dest_changed:
        react_agent = ReActTravelAgent(api_key=api_key)
        inv = react_agent.run_react_investigation(updated_req)
        retrieved_data = inv["retrieved_data"]
        react_steps = inv["react_steps"]

    # Re-execute decomposed sub-tasks
    dest_analysis = state.get("destination_analysis", {})
    attractions = task_2_attraction_discovery(updated_req, dest_analysis, api_key=api_key)
    accommodation = task_3_accommodation_recommendation(updated_req, dest_analysis, api_key=api_key)
    transportation = task_4_transportation_planning(updated_req, dest_analysis, api_key=api_key)
    expenses = task_5_expense_estimation(updated_req, accommodation, transportation, attractions)
    itinerary = task_6_itinerary_generation(updated_req, dest_analysis, attractions, accommodation, transportation, api_key=api_key)

    # Re-evaluate Tree of Thoughts branches with the new parameters
    tot_branches = generate_tot_alternatives(updated_req, attractions, retrieved_data)
    selected_branch = evaluate_and_select_best_tot_branch(tot_branches)

    # Calculate financial delta
    prev_cost = state.get("expense_breakdown").total_estimated_cost if state.get("expense_breakdown") else old_req.budget
    new_cost = expenses.total_estimated_cost
    cost_diff = round(new_cost - prev_cost, 2)

    updated_state: TravelPlanState = {
        **state,
        "request": updated_req,
        "attractions": attractions,
        "accommodation": accommodation,
        "transportation": transportation,
        "expense_breakdown": expenses,
        "itinerary": itinerary,
        "tot_branches": tot_branches,
        "selected_tot_branch": selected_branch,
        "retrieved_data": retrieved_data,
        "react_steps": react_steps
    }

    return {
        "status": "success",
        "updated_state": updated_state,
        "changes_applied": changes_applied,
        "previous_total_cost": prev_cost,
        "new_total_cost": new_cost,
        "cost_diff": cost_diff,
        "is_within_budget": expenses.is_within_budget,
        "budget_variance": expenses.variance
    }
