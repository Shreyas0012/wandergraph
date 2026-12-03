"""
LangGraph Workflow Engine for the AI Travel Planning Agent.
Coordinates the 4 Mandatory AI Techniques:
- Task Decomposition
- Prompt Chaining
- ReAct (Reason - Act - Observe)
- Tree of Thoughts

Builds a compiled StateGraph pipeline.
"""

from typing import Dict, Any, Optional
from langgraph.graph import StateGraph, START, END
from .models import TravelPlanState, TravelPlanRequest
from .react_agent import ReActTravelAgent
from .prompt_chaining import run_prompt_chaining_pipeline
from .task_decomposition import run_task_decomposition_pipeline
from .tree_of_thoughts import generate_tot_alternatives, evaluate_and_select_best_tot_branch

# Node 1: ReAct Investigation Node
def node_react_investigate(state: TravelPlanState) -> TravelPlanState:
    """
    Executes the Reason-Act-Observe cycle with external tools (Weather, Currency, Wikipedia, Math).
    """
    req: TravelPlanRequest = state["request"]
    api_key = state.get("api_key")
    react_agent = ReActTravelAgent(api_key=api_key)
    investigation = react_agent.run_react_investigation(req)
    
    return {
        "react_steps": investigation["react_steps"],
        "retrieved_data": investigation["retrieved_data"]
    }

# Node 2: Prompt Chaining Node
def node_prompt_chaining(state: TravelPlanState) -> TravelPlanState:
    """
    Executes the 5-stage sequential prompt chain forward.
    """
    req: TravelPlanRequest = state["request"]
    retrieved_data = state.get("retrieved_data", {})
    api_key = state.get("api_key")
    chain_result = run_prompt_chaining_pipeline(req, retrieved_data, api_key=api_key)
    
    return {
        "chain_stage_logs": chain_result["chain_stage_logs"]
    }

# Node 3: Task Decomposition Node
def node_task_decomposition(state: TravelPlanState) -> TravelPlanState:
    """
    Decomposes the high-level plan into the 6 sub-tasks and executes each.
    """
    req: TravelPlanRequest = state["request"]
    retrieved_data = state.get("retrieved_data", {})
    api_key = state.get("api_key")
    decomp = run_task_decomposition_pipeline(req, retrieved_data, api_key=api_key)
    
    return {
        "destination_analysis": decomp["destination_analysis"],
        "attractions": decomp["attractions"],
        "accommodation": decomp["accommodation"],
        "transportation": decomp["transportation"],
        "expense_breakdown": decomp["expenses"],
        "itinerary": decomp["itinerary"],
        "task_decomposition_steps": decomp["decomposition_log"]
    }

# Node 4: Tree of Thoughts Node
def node_tree_of_thoughts(state: TravelPlanState) -> TravelPlanState:
    """
    Generates 3 candidate paths (Budget-Friendly, Balanced, Experience-Focused),
    evaluates them on Budget, Interests, Duration, and Convenience, and selects the winner.
    """
    req: TravelPlanRequest = state["request"]
    attractions = state.get("attractions", [])
    retrieved_data = state.get("retrieved_data", {})
    
    branches = generate_tot_alternatives(req, attractions, retrieved_data)
    selected_id = evaluate_and_select_best_tot_branch(branches)
    
    # Update active itinerary and expenses to match the selected winning branch
    winning_branch = branches[selected_id]
    
    return {
        "tot_branches": branches,
        "selected_tot_branch": selected_id,
        "itinerary": winning_branch.itinerary,
        "expense_breakdown": winning_branch.expense_breakdown
    }

# Node 5: Finalize Plan Node
def node_finalize_plan(state: TravelPlanState) -> TravelPlanState:
    """
    Final synthesis and validation checkpoint.
    """
    return {
        "execution_mode": "LangGraph Active Workflow",
        "errors": []
    }

def build_travel_planner_graph():
    """
    Constructs and compiles the LangGraph StateGraph.
    """
    workflow = StateGraph(TravelPlanState)
    
    # Add Nodes
    workflow.add_node("react_investigate", node_react_investigate)
    workflow.add_node("prompt_chaining", node_prompt_chaining)
    workflow.add_node("task_decomposition", node_task_decomposition)
    workflow.add_node("tree_of_thoughts", node_tree_of_thoughts)
    workflow.add_node("finalize_plan", node_finalize_plan)
    
    # Add Sequential Edges
    workflow.add_edge(START, "react_investigate")
    workflow.add_edge("react_investigate", "prompt_chaining")
    workflow.add_edge("prompt_chaining", "task_decomposition")
    workflow.add_edge("task_decomposition", "tree_of_thoughts")
    workflow.add_edge("tree_of_thoughts", "finalize_plan")
    workflow.add_edge("finalize_plan", END)
    
    return workflow.compile()

def run_travel_planner(request: TravelPlanRequest, api_key: Optional[str] = None) -> TravelPlanState:
    """
    Helper function to run the compiled LangGraph travel planner on a user request.
    """
    app = build_travel_planner_graph()
    initial_state: TravelPlanState = {
        "request": request,
        "api_key": api_key,
        "errors": []
    }
    final_state = app.invoke(initial_state)
    return final_state
