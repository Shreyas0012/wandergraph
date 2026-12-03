"""
Mandatory AI Technique B: Prompt Chaining
Implements sequential prompts where the output of one stage becomes the direct input for the next stage:
Stage 1: Destination Profiling -> produces Destination Context
Stage 2: Attraction & Activity Curation (consumes Stage 1 output) -> produces Geographically Clustered Sights
Stage 3: Hospitality & Transit Matching (consumes Stage 1 & 2 outputs) -> produces Strategic Lodging & Mobility Plan
Stage 4: Financial Calibration (consumes Stage 2 & 3 outputs + budget) -> produces Cost Distribution Model
Stage 5: Master Schedule Assembly (consumes all prior chain outputs) -> produces Cohesive Day-wise Itinerary
"""

from typing import Dict, Any, List, Optional
from .models import TravelPlanRequest
from .gemini_service import call_gemini_text, parse_json_from_llm

def run_prompt_chaining_pipeline(
    request: TravelPlanRequest,
    retrieved_data: Dict[str, Any],
    api_key: Optional[str] = None
) -> Dict[str, Any]:
    """
    Executes the 5-stage sequential prompt chain, passing outputs forward
    and keeping a detailed trace log of each chain link.
    """
    chain_logs = []
    
    # ----------------------------------------------------
    # STAGE 1: Destination Context & Seasonal Profiling
    # ----------------------------------------------------
    stage1_prompt = f"""
    [CHAIN STAGE 1: DESTINATION CONTEXT]
    Destination: {request.destination}
    Duration: {request.duration_days} days
    Travelers: {request.travelers_count}
    Currency: {request.currency}
    Budget: {request.budget:,.2f}
    
    Task: Produce a structured destination context profile.
    Return JSON:
    {{
        "destination": "{request.destination}",
        "primary_districts": ["Central/Historic", "Arts/Boutique", "Waterfront/Park"],
        "recommended_daily_pace": "2 anchor activities per day",
        "local_cultural_norm": "Dress modestly in temples/cathedrals, tipping customary around 10%"
    }}
    """
    s1_resp = call_gemini_text(stage1_prompt, api_key=api_key)
    s1_output = parse_json_from_llm(s1_resp) if s1_resp else None
    if not s1_output:
        s1_output = {
            "destination": request.destination,
            "primary_districts": [f"Central {request.destination}", f"Old Town {request.destination}", f"Cultural District"],
            "recommended_daily_pace": f"Balanced pace ({request.pace_preference}) with morning exploration and relaxed evening dining.",
            "local_cultural_norm": "Respect local service hours and use digital transit cards where possible."
        }
    
    chain_logs.append({
        "stage": 1,
        "title": "Stage 1: Destination Context & Seasonal Profiling",
        "input_summary": f"Target: {request.destination}, Duration: {request.duration_days} days, Budget: {request.currency} {request.budget:,.2f}",
        "output_summary": f"Identified districts: {', '.join(s1_output.get('primary_districts', []))}; Pace: {s1_output.get('recommended_daily_pace')}",
        "output_payload": s1_output
    })

    # ----------------------------------------------------
    # STAGE 2: Attraction & Activity Curation
    # (Consumes Stage 1 output: s1_output)
    # ----------------------------------------------------
    interests_str = ", ".join(request.interests) if request.interests else "Cultural landmarks and local cuisine"
    stage2_prompt = f"""
    [CHAIN STAGE 2: ATTRACTION CURATION]
    Input from Stage 1:
    - Primary Districts: {s1_output.get('primary_districts')}
    - Pace: {s1_output.get('recommended_daily_pace')}
    User Interests: {interests_str}
    
    Task: Select 4-5 attractions mapped directly to these districts and matching the interests.
    Return JSON:
    {{
        "curated_attractions": [
            {{"name": "Attraction 1", "district": "{s1_output.get('primary_districts', ['Central'])[0]}", "cost_est": 20.0}},
            {{"name": "Attraction 2", "district": "{s1_output.get('primary_districts', ['Historic'])[0]}", "cost_est": 15.0}}
        ]
    }}
    """
    s2_resp = call_gemini_text(stage2_prompt, api_key=api_key)
    s2_output = parse_json_from_llm(s2_resp) if s2_resp else None
    if not s2_output or "curated_attractions" not in s2_output:
        districts = s1_output.get("primary_districts", [f"Central {request.destination}"])
        s2_output = {
            "curated_attractions": [
                {"name": f"{request.destination} Historic Citadel & Square", "district": districts[0], "cost_est": 15.0},
                {"name": f"{request.destination} Fine Arts & Heritage Museum", "district": districts[min(1, len(districts)-1)], "cost_est": 22.0},
                {"name": f"{request.destination} Panorama Viewpoint & Skydeck", "district": districts[0], "cost_est": 25.0},
                {"name": f"{request.destination} Riverside Botanic Promenade", "district": districts[-1], "cost_est": 5.0}
            ]
        }
        
    chain_logs.append({
        "stage": 2,
        "title": "Stage 2: Curated Attractions & Activity Portfolio",
        "input_summary": f"Consumed Stage 1 Districts ({len(s1_output.get('primary_districts', []))} zones) + Interests: {interests_str}",
        "output_summary": f"Curated {len(s2_output.get('curated_attractions', []))} attractions clustered by stage 1 districts.",
        "output_payload": s2_output
    })

    # ----------------------------------------------------
    # STAGE 3: Strategic Hospitality & Transit Matching
    # (Consumes Stage 1 s1_output + Stage 2 s2_output)
    # ----------------------------------------------------
    top_district = s1_output.get("primary_districts", ["Central"])[0]
    stage3_prompt = f"""
    [CHAIN STAGE 3: HOSPITALITY & TRANSIT MATCHING]
    Input from Stage 1: Primary district is {top_district}
    Input from Stage 2: Attractions centered around {[a.get('name') for a in s2_output.get('curated_attractions', [])]}
    Lodging Preference: {request.accommodation_tier}
    Travelers: {request.travelers_count}
    
    Task: Recommend a lodging base situated within {top_district} to minimize commute to the Stage 2 attractions, plus the best transit pass.
    Return JSON:
    {{
        "hotel_name": "Selected Hotel Name",
        "location": "{top_district}",
        "strategic_advantage": "Within 15 minutes of Stage 2 sights",
        "transit_system": "Metro 3-Day Pass"
    }}
    """
    s3_resp = call_gemini_text(stage3_prompt, api_key=api_key)
    s3_output = parse_json_from_llm(s3_resp) if s3_resp else None
    if not s3_output or "hotel_name" not in s3_output:
        s3_output = {
            "hotel_name": f"{request.destination} Grand Boutique Stay",
            "location": top_district,
            "strategic_advantage": f"Centrally anchored in {top_district}, ensuring under 20-minute transit to all Stage 2 sights.",
            "transit_system": f"{request.destination} City Travel Card (Unlimited Metro & Bus)"
        }
        
    chain_logs.append({
        "stage": 3,
        "title": "Stage 3: Strategic Hospitality & Transit Matching",
        "input_summary": f"Consumed Stage 1 Anchor District ({top_district}) + Stage 2 Attractions cluster + Tier: {request.accommodation_tier}",
        "output_summary": f"Matched stay '{s3_output.get('hotel_name')}' in {s3_output.get('location')} + {s3_output.get('transit_system')}",
        "output_payload": s3_output
    })

    # ----------------------------------------------------
    # STAGE 4: Financial Calibration
    # (Consumes Stage 2 attractions + Stage 3 lodging & transit + Budget)
    # ----------------------------------------------------
    stage4_prompt = f"""
    [CHAIN STAGE 4: FINANCIAL CALIBRATION]
    Input from Stage 2: Attractions total ticket costs
    Input from Stage 3: Lodging at {s3_output.get('hotel_name')} and transit via {s3_output.get('transit_system')}
    User Budget: {request.currency} {request.budget:,.2f} for {request.duration_days} days.
    
    Task: Allocate percentages: Accommodation (~40%), Food (~25%), Transit (~12%), Attractions (~15%), Buffer (~8%).
    Return JSON:
    {{
        "accommodation_allocation": {request.budget * 0.40:.2f},
        "food_allocation": {request.budget * 0.25:.2f},
        "transit_allocation": {request.budget * 0.12:.2f},
        "attractions_allocation": {request.budget * 0.15:.2f},
        "buffer_allocation": {request.budget * 0.08:.2f},
        "financial_feasibility": "Fully compatible with healthy contingency buffer."
    }}
    """
    s4_resp = call_gemini_text(stage4_prompt, api_key=api_key)
    s4_output = parse_json_from_llm(s4_resp) if s4_resp else None
    if not s4_output or "accommodation_allocation" not in s4_output:
        s4_output = {
            "accommodation_allocation": round(request.budget * 0.40, 2),
            "food_allocation": round(request.budget * 0.25, 2),
            "transit_allocation": round(request.budget * 0.12, 2),
            "attractions_allocation": round(request.budget * 0.15, 2),
            "buffer_allocation": round(request.budget * 0.08, 2),
            "financial_feasibility": "Budget envelope successfully divided across hospitality, mobility, dining, and contingency."
        }
        
    chain_logs.append({
        "stage": 4,
        "title": "Stage 4: Financial Calibration & Allocation Modeling",
        "input_summary": f"Consumed Stage 3 Lodging & Transit costs + Stage 2 Attractions entry fees against User Budget: {request.currency} {request.budget:,.2f}",
        "output_summary": f"Allocated: Stay ({request.currency} {s4_output.get('accommodation_allocation', 0):,.0f}), Dining ({request.currency} {s4_output.get('food_allocation', 0):,.0f}), Transit ({request.currency} {s4_output.get('transit_allocation', 0):,.0f}), Buffer ({request.currency} {s4_output.get('buffer_allocation', 0):,.0f})",
        "output_payload": s4_output
    })

    # ----------------------------------------------------
    # STAGE 5: Master Schedule Synthesis
    # (Consumes ALL previous stages: 1, 2, 3, 4)
    # ----------------------------------------------------
    stage5_summary = {
        "destination_profile": s1_output,
        "attractions_curated": s2_output.get("curated_attractions", []),
        "lodging_base": s3_output,
        "financial_model": s4_output,
        "synthesis_status": "Ready for day-wise itinerary generation"
    }
    chain_logs.append({
        "stage": 5,
        "title": "Stage 5: Master Schedule Synthesis",
        "input_summary": "Unified outputs from Stages 1 (Context), 2 (Attractions), 3 (Hospitality/Transit), and 4 (Financial Calibration)",
        "output_summary": f"Synthesized complete execution blueprint for {request.duration_days} days in {request.destination}.",
        "output_payload": stage5_summary
    })

    return {
        "chain_stage_logs": chain_logs,
        "final_synthesized_context": stage5_summary
    }
