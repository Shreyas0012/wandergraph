"""
Data models and TypedDict state schemas for the AI Travel Planning Agent.
"""

from typing import List, Dict, Any, Optional
from pydantic import BaseModel, Field
from typing_extensions import TypedDict

class TravelPlanRequest(BaseModel):
    destination: str = Field(..., description="Target destination city/region/country")
    budget: float = Field(..., gt=0, description="Total budget in selected currency")
    currency: str = Field(default="USD", description="Currency code (USD, EUR, INR, etc.)")
    duration_days: int = Field(..., ge=1, le=30, description="Number of travel days")
    travelers_count: int = Field(..., ge=1, le=20, description="Number of travellers")
    interests: List[str] = Field(default_factory=list, description="Traveler interests and preferences")
    accommodation_tier: str = Field(default="Comfort / 3-Star Hotel", description="Preferred lodging tier")
    pace_preference: str = Field(default="Balanced", description="Pacing preference: Relaxed, Balanced, Fast-Paced")

class AttractionRecommendation(BaseModel):
    name: str
    category: str
    description: str
    estimated_cost: float
    duration_hours: float
    best_time: str
    is_retrieved_data: bool = False
    source_note: str = "AI Projection"

class AccommodationRecommendation(BaseModel):
    name: str
    type: str
    price_per_night: float
    total_price: float
    location: str
    amenities: List[str]
    compatibility_rating: str
    is_retrieved_data: bool = False

class TransportationRecommendation(BaseModel):
    transit_mode: str
    daily_cost_per_person: float
    total_transit_cost: float
    airport_transfer_cost: float
    tips: List[str]
    is_retrieved_data: bool = False

class DayActivity(BaseModel):
    time_slot: str  # Morning, Afternoon, Evening
    activity_name: str
    description: str
    location: str
    estimated_cost: float
    transport_suggestion: str

class ItineraryDay(BaseModel):
    day_number: int
    theme: str
    activities: List[DayActivity]
    day_estimated_cost: float
    meals_recommendation: Dict[str, str]

class ExpenseBreakdown(BaseModel):
    accommodation_total: float
    transport_total: float
    attractions_total: float
    food_total: float
    miscellaneous_buffer: float
    total_estimated_cost: float
    user_budget: float
    variance: float  # user_budget - total_estimated_cost
    is_within_budget: bool
    budget_utilization_pct: float
    optimization_suggestions: List[str]

class ToTBranch(BaseModel):
    branch_id: str  # budget_friendly, balanced, experience_focused
    name: str
    summary: str
    total_estimated_cost: float
    budget_score: float  # 1-10
    interest_score: float  # 1-10
    duration_score: float  # 1-10
    convenience_score: float  # 1-10
    composite_score: float  # weighted average
    selection_rationale: str
    itinerary: List[ItineraryDay]
    expense_breakdown: ExpenseBreakdown

class ReActLogStep(BaseModel):
    step_number: int
    thought: str
    action: str
    action_input: str
    observation: str
    timestamp: str

# LangGraph State definition
class TravelPlanState(TypedDict, total=False):
    request: TravelPlanRequest
    api_key: Optional[str]
    model_name: Optional[str]
    destination_analysis: Dict[str, Any]
    attractions: List[AttractionRecommendation]
    accommodation: AccommodationRecommendation
    transportation: TransportationRecommendation
    expense_breakdown: ExpenseBreakdown
    itinerary: List[ItineraryDay]
    tot_branches: Dict[str, ToTBranch]
    selected_tot_branch: str
    react_steps: List[ReActLogStep]
    retrieved_data: Dict[str, Any]
    chain_stage_logs: List[Dict[str, str]]
    task_decomposition_steps: List[Dict[str, Any]]
    execution_mode: str  # 'gemini_api' or 'heuristic_fallback'
    errors: List[str]
