"""
End-to-End Automated Test Suite for AI Travel Planning Agent
Verifies:
1. Task Decomposition (All 6 sub-tasks)
2. Prompt Chaining (All 5 stages)
3. ReAct (Reason - Act - Observe loop)
4. Tree of Thoughts (3 alternative branches and scoring matrix)
5. Dynamic Itinerary Modification (budget, destination, duration, lodging)
6. External Live API Tools (Open-Meteo, Open Exchange Rates, Wikipedia)
"""

import sys
import unittest
from core.models import TravelPlanRequest, TravelPlanState
from core.tools import (
    get_destination_weather,
    get_live_currency_rate,
    get_destination_verified_info,
    calculate_precise_budget
)
from core.task_decomposition import run_task_decomposition_pipeline
from core.prompt_chaining import run_prompt_chaining_pipeline
from core.react_agent import ReActTravelAgent
from core.tree_of_thoughts import generate_tot_alternatives, evaluate_and_select_best_tot_branch
from core.graph import run_travel_planner
from core.dynamic_modifier import apply_dynamic_modification

class TestTravelAgent(unittest.TestCase):

    def setUp(self):
        self.sample_request = TravelPlanRequest(
            destination="Rome",
            budget=1800.0,
            currency="USD",
            duration_days=4,
            travelers_count=2,
            interests=["Culture & History", "Gastronomy & Food"],
            accommodation_tier="Comfort / 3-Star Hotel",
            pace_preference="Balanced"
        )

    def test_live_api_tools(self):
        """Test live weather, currency, and encyclopedic retrieval."""
        # 1. Weather
        weather = get_destination_weather("Rome")
        self.assertIn("status", weather)
        if weather.get("status") == "success":
            self.assertTrue(weather.get("is_retrieved_data"))
            self.assertIsNotNone(weather.get("current_temp_c"))
            
        # 2. Currency
        curr = get_live_currency_rate("USD", "EUR")
        self.assertIn(curr.get("status"), ["success", "fallback"])
        self.assertGreater(curr.get("rate"), 0)
        
        # 3. Wikipedia
        wiki = get_destination_verified_info("Rome")
        self.assertIn(wiki.get("status"), ["success", "fallback"])
        self.assertTrue(len(wiki.get("summary", "")) > 10)

    def test_task_decomposition(self):
        """Test Mandatory Technique A: 6 decomposed tasks."""
        retrieved_data = {"wiki": {"summary": "Rome is the capital of Italy."}}
        decomp = run_task_decomposition_pipeline(self.sample_request, retrieved_data)
        
        self.assertEqual(len(decomp["decomposition_log"]), 6)
        self.assertIn("destination_analysis", decomp)
        self.assertIn("attractions", decomp)
        self.assertIn("accommodation", decomp)
        self.assertIn("transportation", decomp)
        self.assertIn("expenses", decomp)
        self.assertIn("itinerary", decomp)
        self.assertEqual(len(decomp["itinerary"]), self.sample_request.duration_days)

    def test_prompt_chaining(self):
        """Test Mandatory Technique B: 5 sequential prompt stages."""
        retrieved_data = {"wiki": {"summary": "Historical city with rich heritage."}}
        chains = run_prompt_chaining_pipeline(self.sample_request, retrieved_data)
        
        chain_logs = chains.get("chain_stage_logs", [])
        self.assertEqual(len(chain_logs), 5)
        # Stage 2 must consume stage 1 output
        self.assertIn("Stage 1", chain_logs[1]["input_summary"])
        # Stage 5 must unify prior stages
        self.assertIn("Stages 1", chain_logs[4]["input_summary"])

    def test_react_agent(self):
        """Test Mandatory Technique C: Reason-Act-Observe cycle."""
        agent = ReActTravelAgent()
        investigation = agent.run_react_investigation(self.sample_request)
        
        steps = investigation.get("react_steps", [])
        self.assertGreaterEqual(len(steps), 4)
        
        for step in steps:
            self.assertTrue(step.thought.startswith("Step "))
            self.assertIsNotNone(step.action)
            self.assertTrue(step.observation.startswith("Observation:"))

    def test_tree_of_thoughts(self):
        """Test Mandatory Technique D: 3 branches and multi-criteria scoring."""
        branches = generate_tot_alternatives(self.sample_request, [], {})
        self.assertEqual(len(branches), 3)
        self.assertIn("budget_friendly", branches)
        self.assertIn("balanced", branches)
        self.assertIn("experience_focused", branches)
        
        for b_id, b in branches.items():
            self.assertGreater(b.budget_score, 0)
            self.assertGreater(b.interest_score, 0)
            self.assertGreater(b.duration_score, 0)
            self.assertGreater(b.convenience_score, 0)
            self.assertGreater(b.composite_score, 0)
            self.assertEqual(len(b.itinerary), self.sample_request.duration_days)
            
        winner = evaluate_and_select_best_tot_branch(branches)
        self.assertIn(winner, ["budget_friendly", "balanced", "experience_focused"])

    def test_full_langgraph_pipeline(self):
        """Test complete compiled LangGraph workflow execution."""
        state = run_travel_planner(self.sample_request)
        self.assertIsNotNone(state.get("selected_tot_branch"))
        self.assertEqual(len(state.get("itinerary", [])), self.sample_request.duration_days)
        self.assertIsNotNone(state.get("expense_breakdown"))
        self.assertGreater(state["expense_breakdown"].total_estimated_cost, 0)

    def test_dynamic_modification(self):
        """Test Dynamic Itinerary Modification functionality."""
        initial_state = run_travel_planner(self.sample_request)
        initial_cost = initial_state["expense_breakdown"].total_estimated_cost
        
        # Modify: Duration from 4 to 6 days, Budget from 1800 to 2500, tier to Luxury
        mod = apply_dynamic_modification(
            state=initial_state,
            new_budget=2500.0,
            new_duration_days=6,
            new_accommodation_tier="Luxury / 5-Star Resort",
            new_interests=["Culture & History", "Gastronomy & Food", "Adventure & Outdoors"]
        )
        self.assertEqual(mod.get("status"), "success")
        updated_state = mod["updated_state"]
        self.assertEqual(updated_state["request"].duration_days, 6)
        self.assertEqual(updated_state["request"].budget, 2500.0)
        self.assertEqual(len(updated_state["itinerary"]), 6)
        self.assertNotEqual(mod["new_total_cost"], initial_cost)
        self.assertGreater(len(mod["changes_applied"]), 0)

if __name__ == "__main__":
    unittest.main()
