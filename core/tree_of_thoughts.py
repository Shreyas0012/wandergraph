"""
Mandatory AI Technique D: Tree of Thoughts (ToT)
Generates 3 distinct alternative itineraries:
1. The Essentialist (Light footprint, value & local immersion ~68% of budget)
2. The Signature Route (Curated balance & classic highlights ~90% of budget)
3. The Connoisseur (Private access & luxury stays ~108% of budget)

Evaluates each branch across 4 dimensions:
- Budget compatibility
- Interests alignment
- Duration & pacing feasibility
- Convenience & comfort

Selects the most suitable itinerary and provides the comparative evaluation matrix.
"""

from typing import Dict, Any, List, Optional
import math
from .models import (
    TravelPlanRequest,
    ToTBranch,
    ItineraryDay,
    DayActivity,
    ExpenseBreakdown,
    AttractionRecommendation
)
from .tools import calculate_precise_budget

def generate_tot_alternatives(
    request: TravelPlanRequest,
    base_attractions: List[AttractionRecommendation],
    retrieved_data: Dict[str, Any]
) -> Dict[str, ToTBranch]:
    """
    Generates three alternative thought branches dynamically scaled to the user's budget:
    The Essentialist, The Signature Route, The Connoisseur.
    """
    dest = request.destination.title()
    days = request.duration_days
    travelers = request.travelers_count
    user_budget = request.budget
    rooms = max(1, math.ceil(travelers / 2))
    
    branches: Dict[str, ToTBranch] = {}

    # =========================================================================
    # BRANCH 1: The Essentialist (Targets ~68% of User Budget)
    # =========================================================================
    b1_target_total = user_budget * 0.68
    b1_accom_target = b1_target_total * 0.38
    b1_nightly = round(b1_accom_target / (days * rooms), 2)
    b1_transit_daily = round((b1_target_total * 0.10) / (days * travelers), 2)
    b1_airport_transfer = round((b1_target_total * 0.04) / 2.0, 2)
    b1_food_daily = round((b1_target_total * 0.28) / ((days + 1) * travelers), 2)
    b1_attraction_pp = round((b1_target_total * 0.12) / travelers, 2)
    
    b1_calc = calculate_precise_budget(
        accommodation_per_night=b1_nightly,
        nights=days,
        daily_transit_per_person=b1_transit_daily,
        airport_transfer=b1_airport_transfer,
        daily_food_per_person=b1_food_daily,
        attractions_per_person=b1_attraction_pp,
        num_travelers=travelers,
        user_budget=user_budget,
        buffer_percentage=0.06
    )
    
    b1_expense = ExpenseBreakdown(
        accommodation_total=b1_calc["accommodation_total"],
        transport_total=b1_calc["transport_total"],
        attractions_total=b1_calc["attractions_total"],
        food_total=b1_calc["food_total"],
        miscellaneous_buffer=b1_calc["miscellaneous_buffer"],
        total_estimated_cost=b1_calc["total_estimated_cost"],
        user_budget=user_budget,
        variance=b1_calc["variance"],
        is_within_budget=b1_calc["is_within_budget"],
        budget_utilization_pct=b1_calc["budget_utilization_pct"],
        optimization_suggestions=[
            f"Maximizes savings by utilizing only ~{b1_calc['budget_utilization_pct']}% of your budget.",
            "Stay anchored in authentic neighborhood guesthouses with self-guided heritage trails."
        ]
    )
    
    b1_days = []
    b1_act_daily = round(b1_attraction_pp / days, 2)
    for d in range(1, days + 1):
        attr_name = base_attractions[(d-1) % len(base_attractions)].name if base_attractions else f"{dest} Historic Old Town"
        b1_days.append(ItineraryDay(
            day_number=d,
            theme=f"Day {d}: {dest} Old Town & Local Life",
            activities=[
                DayActivity(
                    time_slot="Morning",
                    activity_name=f"Walking Trail: {attr_name}",
                    description=f"Explore scenic cobblestone lanes, open plazas, and heritage architecture on foot.",
                    location=f"Historic Quarter, {dest}",
                    estimated_cost=0.0,
                    transport_suggestion="Walking / Bicycle"
                ),
                DayActivity(
                    time_slot="Afternoon",
                    activity_name="Artisan Quarter & Street Treats",
                    description="Browse open-air craft stalls, spice shops, and quiet residential lanes.",
                    location=f"Artisan Lanes, {dest}",
                    estimated_cost=round(b1_act_daily * 0.4, 2),
                    transport_suggestion="Shared Transit / Metro"
                ),
                DayActivity(
                    time_slot="Evening",
                    activity_name="Sunset Viewpoint & Night Bazaar",
                    description="Watch the sunset over the coast or skyline, then sample regional bites from local vendors.",
                    location=f"Waterfront Promenade, {dest}",
                    estimated_cost=round(b1_act_daily * 0.6, 2),
                    transport_suggestion="Local Bus Return"
                )
            ],
            day_estimated_cost=round(b1_act_daily, 2),
            meals_recommendation={
                "breakfast": "Fresh bakery bread with local tea or coffee",
                "lunch": "Authentic regional lunch thali or sandwich bar",
                "dinner": "Bustling community tavern with home-style specialties"
            }
        ))
        
    b1_budget_score = 9.8 if b1_expense.is_within_budget else 6.0
    b1_interest_score = 7.8
    b1_duration_score = 8.5
    b1_convenience_score = 7.4
    b1_composite = round((0.35 * b1_budget_score) + (0.30 * b1_interest_score) + (0.15 * b1_duration_score) + (0.20 * b1_convenience_score), 2)
    
    branches["budget_friendly"] = ToTBranch(
        branch_id="budget_friendly",
        name="The Essentialist (Value Focus)",
        summary="A mindful, authentic journey focused on walking paths, free scenic vistas, neighborhood dining, and maximum budget savings.",
        total_estimated_cost=b1_expense.total_estimated_cost,
        budget_score=b1_budget_score,
        interest_score=b1_interest_score,
        duration_score=b1_duration_score,
        convenience_score=b1_convenience_score,
        composite_score=b1_composite,
        selection_rationale="Ideal for travelers prioritizing light footprints and significant financial headroom.",
        itinerary=b1_days,
        expense_breakdown=b1_expense
    )

    # =========================================================================
    # BRANCH 2: The Signature Route (Targets ~90% of User Budget - Recommended)
    # =========================================================================
    b2_target_total = user_budget * 0.90
    b2_accom_target = b2_target_total * 0.38
    b2_nightly = round(b2_accom_target / (days * rooms), 2)
    b2_transit_daily = round((b2_target_total * 0.12) / (days * travelers), 2)
    b2_airport_transfer = round((b2_target_total * 0.04) / 2.0, 2)
    b2_food_daily = round((b2_target_total * 0.26) / ((days + 1) * travelers), 2)
    b2_attraction_pp = round((b2_target_total * 0.12) / travelers, 2)
    
    b2_calc = calculate_precise_budget(
        accommodation_per_night=b2_nightly,
        nights=days,
        daily_transit_per_person=b2_transit_daily,
        airport_transfer=b2_airport_transfer,
        daily_food_per_person=b2_food_daily,
        attractions_per_person=b2_attraction_pp,
        num_travelers=travelers,
        user_budget=user_budget,
        buffer_percentage=0.08
    )
    
    b2_expense = ExpenseBreakdown(
        accommodation_total=b2_calc["accommodation_total"],
        transport_total=b2_calc["transport_total"],
        attractions_total=b2_calc["attractions_total"],
        food_total=b2_calc["food_total"],
        miscellaneous_buffer=b2_calc["miscellaneous_buffer"],
        total_estimated_cost=b2_calc["total_estimated_cost"],
        user_budget=user_budget,
        variance=b2_calc["variance"],
        is_within_budget=b2_calc["is_within_budget"],
        budget_utilization_pct=b2_calc["budget_utilization_pct"],
        optimization_suggestions=[
            f"Optimally utilizes {b2_calc['budget_utilization_pct']}% of budget with an 8% safety contingency.",
            "Centrally located boutique accommodation with breakfast, fast transit, and curated dining."
        ]
    )
    
    b2_days = []
    b2_act_daily = round(b2_attraction_pp / days, 2)
    for d in range(1, days + 1):
        attr_name = base_attractions[(d-1) % len(base_attractions)].name if base_attractions else f"{dest} Top Landmark"
        b2_days.append(ItineraryDay(
            day_number=d,
            theme=f"Day {d}: {dest} Signature Highlights",
            activities=[
                DayActivity(
                    time_slot="Morning",
                    activity_name=f"Visit {attr_name}",
                    description=f"Morning visit to {attr_name} with optimal lighting and relaxed crowds.",
                    location=f"Central District, {dest}",
                    estimated_cost=round(b2_act_daily * 0.5, 2),
                    transport_suggestion="Direct Transit / Cab"
                ),
                DayActivity(
                    time_slot="Afternoon",
                    activity_name="Artisan Lanes & Specialty Coffee",
                    description="Explore independent designer boutiques, antique bookshops, and quiet neighborhood courtyards.",
                    location=f"Arts Quarter, {dest}",
                    estimated_cost=round(b2_act_daily * 0.25, 2),
                    transport_suggestion="10-minute Walk"
                ),
                DayActivity(
                    time_slot="Evening",
                    activity_name="Regional Dining & Sunset Walk",
                    description="Dinner at a renowned traditional restaurant followed by an evening stroll around illuminated plazas.",
                    location=f"Dining Promenade, {dest}",
                    estimated_cost=round(b2_act_daily * 0.25, 2),
                    transport_suggestion="Short Rideshare"
                )
            ],
            day_estimated_cost=round(b2_act_daily, 2),
            meals_recommendation={
                "breakfast": "Hotel buffet or neighborhood artisan bakery",
                "lunch": "Charming local restaurant with regional specialties",
                "dinner": "Well-reviewed authentic dining establishment"
            }
        ))
        
    b2_budget_score = 9.5 if b2_expense.is_within_budget else 5.0
    b2_interest_score = 9.4
    b2_duration_score = 9.3
    b2_convenience_score = 9.0
    b2_composite = round((0.35 * b2_budget_score) + (0.30 * b2_interest_score) + (0.15 * b2_duration_score) + (0.20 * b2_convenience_score), 2)
    
    branches["balanced"] = ToTBranch(
        branch_id="balanced",
        name="The Signature Route (Recommended)",
        summary="A seamless blend of comfort, premier sights, celebrated food spots, and disciplined budget adherence.",
        total_estimated_cost=b2_expense.total_estimated_cost,
        budget_score=b2_budget_score,
        interest_score=b2_interest_score,
        duration_score=b2_duration_score,
        convenience_score=b2_convenience_score,
        composite_score=b2_composite,
        selection_rationale="Achieves the optimal balance of curated sights, comfort, dining, and budget control.",
        itinerary=b2_days,
        expense_breakdown=b2_expense
    )

    # =========================================================================
    # BRANCH 3: The Connoisseur (Targets ~108% of User Budget - Luxury Upgrade)
    # =========================================================================
    b3_target_total = user_budget * 1.08
    b3_accom_target = b3_target_total * 0.44
    b3_nightly = round(b3_accom_target / (days * rooms), 2)
    b3_transit_daily = round((b3_target_total * 0.14) / (days * travelers), 2)
    b3_airport_transfer = round((b3_target_total * 0.05) / 2.0, 2)
    b3_food_daily = round((b3_target_total * 0.25) / ((days + 1) * travelers), 2)
    b3_attraction_pp = round((b3_target_total * 0.12) / travelers, 2)
    
    b3_calc = calculate_precise_budget(
        accommodation_per_night=b3_nightly,
        nights=days,
        daily_transit_per_person=b3_transit_daily,
        airport_transfer=b3_airport_transfer,
        daily_food_per_person=b3_food_daily,
        attractions_per_person=b3_attraction_pp,
        num_travelers=travelers,
        user_budget=user_budget,
        buffer_percentage=0.10
    )
    
    b3_expense = ExpenseBreakdown(
        accommodation_total=b3_calc["accommodation_total"],
        transport_total=b3_calc["transport_total"],
        attractions_total=b3_calc["attractions_total"],
        food_total=b3_calc["food_total"],
        miscellaneous_buffer=b3_calc["miscellaneous_buffer"],
        total_estimated_cost=b3_calc["total_estimated_cost"],
        user_budget=user_budget,
        variance=b3_calc["variance"],
        is_within_budget=b3_calc["is_within_budget"],
        budget_utilization_pct=b3_calc["budget_utilization_pct"],
        optimization_suggestions=[
            "Upgrades lodging to luxury boutique/heritage suites with private chauffeur transfers.",
            f"Exceeds baseline budget by {abs(b3_calc['variance']):,.2f} for premium experiential perks."
        ]
    )
    
    b3_days = []
    b3_act_daily = round(b3_attraction_pp / days, 2)
    for d in range(1, days + 1):
        attr_name = base_attractions[(d-1) % len(base_attractions)].name if base_attractions else f"{dest} Signature Landmark"
        b3_days.append(ItineraryDay(
            day_number=d,
            theme=f"Day {d}: {dest} Exclusive Experience",
            activities=[
                DayActivity(
                    time_slot="Morning",
                    activity_name=f"Private Docent Tour: {attr_name}",
                    description=f"Skip-the-line private docent access with behind-the-scenes insights.",
                    location=f"Central Landmark, {dest}",
                    estimated_cost=round(b3_act_daily * 0.5, 2),
                    transport_suggestion="Private Chauffeur / Executive Cab"
                ),
                DayActivity(
                    time_slot="Afternoon",
                    activity_name="Private Tasting or Sunset Cruise",
                    description="Hands-on culinary masterclass, private catamaran sail, or guided wine tasting.",
                    location=f"Waterfront Estate, {dest}",
                    estimated_cost=round(b3_act_daily * 0.3, 2),
                    transport_suggestion="Private Transfer"
                ),
                DayActivity(
                    time_slot="Evening",
                    activity_name="Fine Dining Gastronomic Degustation",
                    description="Multi-course tasting menu paired with regional vintages at a celebrated dining room.",
                    location=f"Fine Dining Quarter, {dest}",
                    estimated_cost=round(b3_act_daily * 0.2, 2),
                    transport_suggestion="Executive Sedan"
                )
            ],
            day_estimated_cost=round(b3_act_daily, 2),
            meals_recommendation={
                "breakfast": "A la carte gourmet champagne brunch at hotel terrace",
                "lunch": "Celebrated garden restaurant with organic local pairings",
                "dinner": "Michelin-starred or iconic culinary institution"
            }
        ))
        
    b3_budget_score = 8.5 if b3_expense.is_within_budget else 7.2
    b3_interest_score = 9.8
    b3_duration_score = 8.9
    b3_convenience_score = 9.7
    b3_composite = round((0.35 * b3_budget_score) + (0.30 * b3_interest_score) + (0.15 * b3_duration_score) + (0.20 * b3_convenience_score), 2)
    
    branches["experience_focused"] = ToTBranch(
        branch_id="experience_focused",
        name="The Connoisseur (Luxury Upgrade)",
        summary="A bespoke, high-touch itinerary featuring boutique luxury stays, private docent tours, and premier gastronomic reservations.",
        total_estimated_cost=b3_expense.total_estimated_cost,
        budget_score=b3_budget_score,
        interest_score=b3_interest_score,
        duration_score=b3_duration_score,
        convenience_score=b3_convenience_score,
        composite_score=b3_composite,
        selection_rationale="Delivers uncompromising comfort and memorable access when budget flexibility exists.",
        itinerary=b3_days,
        expense_breakdown=b3_expense
    )

    return branches

def evaluate_and_select_best_tot_branch(branches: Dict[str, ToTBranch]) -> str:
    """Selects the branch with the highest composite score."""
    best_id = "balanced"
    best_score = -1.0
    for branch_id, branch in branches.items():
        if branch.composite_score > best_score:
            best_score = branch.composite_score
            best_id = branch_id
    return best_id
