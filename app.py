"""
Wanderlust - AI Travel Planning Agent
Clean, modern typography with high contrast and crystal-clear legibility.

Core Technologies:
- Python, Streamlit, Gemini API, LangGraph
- Task Decomposition, Prompt Chaining, ReAct Grounding, Tree of Thoughts
"""

import streamlit as st
import os
import pandas as pd
from typing import List, Dict, Any

from core.config import (
    get_gemini_api_key,
    DEFAULT_MODEL,
    SUPPORTED_MODELS,
    SUPPORTED_CURRENCIES,
    POPULAR_INTERESTS,
    ACCOMMODATION_TIERS
)
from core.models import TravelPlanRequest, TravelPlanState
from core.graph import run_travel_planner
from core.dynamic_modifier import apply_dynamic_modification

# -----------------------------------------------------------------------------
# PAGE CONFIGURATION (Clean, High-Legibility Typography)
# -----------------------------------------------------------------------------
st.set_page_config(
    page_title="Wanderlust - Travel Planner",
    page_icon="🧭",
    layout="wide",
    initial_sidebar_state="expanded"
)

# Ultra-clear modern typography stack (Optimized for Windows ClearType & high legibility)
st.markdown("""
<style>
    /* Clean, crisp system font stack - zero blur, maximum sharpness */
    html, body, [class*="css"], .stMarkdown, p, div, span, label {
        font-family: -apple-system, BlinkMacSystemFont, "Segoe UI", Roboto, Inter, "Helvetica Neue", Arial, sans-serif !important;
        letter-spacing: normal !important;
    }

    /* Page Header */
    .brand-title {
        font-size: 1.8rem;
        font-weight: 700;
        color: #EA580C;
        margin-bottom: 0.2rem;
        letter-spacing: -0.01em;
    }
    .brand-sub {
        font-size: 0.95rem;
        opacity: 0.85;
        margin-bottom: 1.2rem;
    }

    /* Crisp Card Containers with high contrast */
    .clean-card {
        background-color: var(--secondary-background-color, rgba(128, 128, 128, 0.08));
        border: 1px solid rgba(234, 88, 12, 0.25);
        border-radius: 10px;
        padding: 1.1rem 1.25rem;
        margin-bottom: 0.85rem;
    }
    .clean-card h4 {
        font-size: 1.1rem;
        font-weight: 700;
        color: #EA580C !important;
        margin: 0 0 0.5rem 0;
    }

    /* High-contrast Pill Tags */
    .tag-pill {
        display: inline-block;
        font-size: 0.75rem;
        font-weight: 700;
        padding: 0.2rem 0.6rem;
        border-radius: 9999px;
        background-color: rgba(234, 88, 12, 0.12);
        color: #EA580C;
        border: 1px solid rgba(234, 88, 12, 0.35);
    }
    .tag-live {
        display: inline-block;
        font-size: 0.75rem;
        font-weight: 700;
        padding: 0.2rem 0.6rem;
        border-radius: 9999px;
        background-color: rgba(16, 185, 129, 0.12);
        color: #10B981;
        border: 1px solid rgba(16, 185, 129, 0.35);
    }

    /* High-contrast Metric Values (Crisp, tabular figures, no clipping) */
    [data-testid="stMetricValue"] {
        font-size: 1.35rem !important;
        font-weight: 700 !important;
        color: inherit !important;
        white-space: nowrap !important;
        font-feature-settings: "tnum" !important;
        line-height: 1.2 !important;
    }
    [data-testid="stMetricLabel"] {
        font-size: 0.8rem !important;
        font-weight: 600 !important;
        text-transform: uppercase;
        letter-spacing: 0.04em;
        opacity: 0.85;
    }
    [data-testid="stMetricDelta"] {
        font-size: 0.82rem !important;
        font-weight: 600 !important;
    }

    /* Crisp Primary Button */
    div.stButton > button[kind="primary"] {
        background-color: #EA580C !important;
        color: #FFFFFF !important;
        border: none !important;
        font-weight: 600 !important;
        border-radius: 8px !important;
        font-size: 0.95rem !important;
        padding: 0.55rem 1.3rem !important;
        box-shadow: 0 2px 8px rgba(234, 88, 12, 0.3) !important;
    }
    div.stButton > button[kind="primary"]:hover {
        background-color: #C2410C !important;
    }
</style>
""", unsafe_allow_html=True)

# -----------------------------------------------------------------------------
# SESSION STATE INITIALIZATION
# -----------------------------------------------------------------------------
if "plan_state" not in st.session_state:
    st.session_state.plan_state = None
if "last_modification" not in st.session_state:
    st.session_state.last_modification = None

# -----------------------------------------------------------------------------
# SIDEBAR: CONTROLS & DYNAMIC MODIFICATION
# -----------------------------------------------------------------------------
with st.sidebar:
    st.markdown("<h2 style='color:#EA580C; margin:0;'>Wanderlust</h2>", unsafe_allow_html=True)
    st.caption("AI Travel Planner")
    
    # API Key Configuration
    env_key = get_gemini_api_key()
    api_key_input = st.text_input(
        "Gemini API Key (optional)",
        value=env_key if env_key else "",
        type="password",
        help="Optional: leave blank to use verified destination templates."
    )
    if api_key_input:
        os.environ["GEMINI_API_KEY"] = api_key_input
        
    model_choice = st.selectbox("Model", SUPPORTED_MODELS, index=0)
    
    st.divider()
    
    # Quick Preset Picker
    preset = st.selectbox(
        "Preset Trips:",
        [
            "Custom Request",
            "Goa: 4 Days Beach & Culture (INR)",
            "Paris: 5 Days Culture & Dining (USD)",
            "Tokyo: 7 Days Shrines & Sights (USD)",
            "Rome: 4 Days Ancient Heritage (EUR)"
        ]
    )
    
    default_dest = "Goa"
    default_budget = 18000.0
    default_days = 4
    default_travelers = 2
    default_curr = "INR"
    default_interests = ["Culture & History", "Gastronomy & Food"]
    
    if preset == "Goa: 4 Days Beach & Culture (INR)":
        default_dest = "Goa"
        default_budget = 18000.0
        default_days = 4
        default_curr = "INR"
        default_interests = ["Culture & History", "Gastronomy & Food", "Relaxation & Wellness"]
    elif preset == "Paris: 5 Days Culture & Dining (USD)":
        default_dest = "Paris"
        default_budget = 2200.0
        default_days = 5
        default_curr = "USD"
        default_interests = ["Culture & History", "Gastronomy & Food"]
    elif preset == "Tokyo: 7 Days Shrines & Sights (USD)":
        default_dest = "Tokyo"
        default_budget = 3000.0
        default_days = 7
        default_curr = "USD"
        default_interests = ["Culture & History", "Gastronomy & Food"]
    elif preset == "Rome: 4 Days Ancient Heritage (EUR)":
        default_dest = "Rome"
        default_budget = 1600.0
        default_days = 4
        default_curr = "EUR"
        default_interests = ["Culture & History", "Gastronomy & Food"]

    destination_val = st.text_input("Destination", value=default_dest)
    
    col_c1, col_c2 = st.columns([1, 1.3])
    with col_c1:
        currency_val = st.selectbox("Currency", SUPPORTED_CURRENCIES, index=SUPPORTED_CURRENCIES.index(default_curr) if default_curr in SUPPORTED_CURRENCIES else 0)
    with col_c2:
        budget_val = st.number_input("Budget", min_value=100.0, max_value=2000000.0, value=default_budget, step=500.0)
        
    col_t1, col_t2 = st.columns(2)
    with col_t1:
        duration_val = st.number_input("Days", min_value=1, max_value=21, value=default_days)
    with col_t2:
        travelers_val = st.number_input("Travelers", min_value=1, max_value=15, value=default_travelers)
        
    interests_val = st.multiselect("Interests", POPULAR_INTERESTS, default=default_interests)
    tier_val = st.selectbox("Lodging", ACCOMMODATION_TIERS, index=1)
    pace_val = st.selectbox("Pace", ["Relaxed", "Balanced", "Fast-Paced"], index=1)

    generate_btn = st.button("Generate Plan", type="primary", use_container_width=True)

    # -------------------------------------------------------------------------
    # DYNAMIC MODIFICATION (In Sidebar)
    # -------------------------------------------------------------------------
    if st.session_state.plan_state:
        st.divider()
        with st.expander("⚡ Modify Current Plan"):
            st.caption("Change constraints and recalculate dynamically:")
            m_dest = st.text_input("New Destination", value=st.session_state.plan_state["request"].destination, key="sb_m_dest")
            m_budget = st.number_input("New Budget", value=float(st.session_state.plan_state["request"].budget), step=500.0, key="sb_m_budget")
            m_days = st.number_input("New Days", min_value=1, max_value=21, value=int(st.session_state.plan_state["request"].duration_days), key="sb_m_days")
            m_tier = st.selectbox("New Lodging", ACCOMMODATION_TIERS, index=ACCOMMODATION_TIERS.index(st.session_state.plan_state["request"].accommodation_tier) if st.session_state.plan_state["request"].accommodation_tier in ACCOMMODATION_TIERS else 0, key="sb_m_tier")
            m_interests = st.multiselect("New Interests", POPULAR_INTERESTS, default=st.session_state.plan_state["request"].interests, key="sb_m_interests")
            
            if st.button("Apply Changes", type="secondary", use_container_width=True):
                with st.spinner("Recalibrating..."):
                    mod_res = apply_dynamic_modification(
                        state=st.session_state.plan_state,
                        new_budget=m_budget,
                        new_destination=m_dest,
                        new_duration_days=m_days,
                        new_interests=m_interests,
                        new_accommodation_tier=m_tier,
                        api_key=api_key_input
                    )
                    if mod_res.get("status") == "success":
                        st.session_state.plan_state = mod_res["updated_state"]
                        st.session_state.last_modification = mod_res
                        st.rerun()

# -----------------------------------------------------------------------------
# MAIN VIEW HEADER
# -----------------------------------------------------------------------------
st.markdown('<div class="brand-title">Wanderlust Itinerary</div>', unsafe_allow_html=True)
st.markdown('<div class="brand-sub">Curated day-wise schedule, verified local climate data, and itemized budget.</div>', unsafe_allow_html=True)

# -----------------------------------------------------------------------------
# PIPELINE EXECUTION
# -----------------------------------------------------------------------------
if generate_btn:
    with st.spinner("Generating itinerary..."):
        req = TravelPlanRequest(
            destination=destination_val.strip(),
            budget=float(budget_val),
            currency=currency_val,
            duration_days=int(duration_val),
            travelers_count=int(travelers_val),
            interests=interests_val,
            accommodation_tier=tier_val,
            pace_preference=pace_val
        )
        try:
            st.session_state.plan_state = run_travel_planner(req, api_key=api_key_input)
            st.session_state.last_modification = None
        except Exception as e:
            st.error(f"Error: {e}")

# -----------------------------------------------------------------------------
# PRESENTATION VIEW
# -----------------------------------------------------------------------------
state: TravelPlanState = st.session_state.plan_state

if state:
    active_req: TravelPlanRequest = state["request"]
    expense: Any = state.get("expense_breakdown")
    itinerary: List[Any] = state.get("itinerary", [])
    tot_branches: Dict[str, Any] = state.get("tot_branches", {})
    selected_branch_id: str = state.get("selected_tot_branch", "balanced")
    retrieved_data: Dict[str, Any] = state.get("retrieved_data", {})
    weather_info = retrieved_data.get("weather", {})
    currency_info = retrieved_data.get("currency", {})

    # Modification alert (brief)
    if st.session_state.last_modification:
        mod_tele = st.session_state.last_modification
        st.info(f"Updated: {'; '.join(mod_tele.get('changes_applied', []))} (New spend: {active_req.currency} {mod_tele.get('new_total_cost', 0):,.2f})")

    # -------------------------------------------------------------------------
    # TOP 3 METRICS (High contrast, crystal clear numbers)
    # -------------------------------------------------------------------------
    col_m1, col_m2, col_m3 = st.columns(3)
    with col_m1:
        st.metric(
            label="Destination & Duration",
            value=f"{active_req.destination.title()} • {active_req.duration_days} Days",
            delta=f"{active_req.travelers_count} Travelers",
            delta_color="off"
        )
    with col_m2:
        st.metric(
            label="Projected Spend",
            value=f"{active_req.currency} {expense.total_estimated_cost:,.2f}",
            delta=f"Budget: {active_req.currency} {active_req.budget:,.2f}",
            delta_color="off"
        )
    with col_m3:
        st.metric(
            label="Budget Feasibility",
            value="Within Budget ✅" if expense.is_within_budget else "Over Budget ⚠️",
            delta=f"{'+' if expense.variance >= 0 else ''}{active_req.currency} {expense.variance:,.2f} variance",
            delta_color="normal" if expense.is_within_budget else "inverse"
        )

    st.write("")

    # -------------------------------------------------------------------------
    # 4 STREAMLINED TABS
    # -------------------------------------------------------------------------
    tab_itinerary, tab_sights, tab_expenses, tab_ai = st.tabs([
        "📅 Day-by-Day Schedule",
        "🏛️ Sights & Stays",
        "💰 Budget & Expenses",
        "🧠 Travel Styles & AI Logic"
    ])

    # -------------------------------------------------------------------------
    # TAB 1: DAY-BY-DAY SCHEDULE
    # -------------------------------------------------------------------------
    with tab_itinerary:
        for day in itinerary:
            with st.container():
                st.markdown(f"""
                <div class="clean-card">
                    <div style="display:flex; justify-content:space-between; align-items:center; margin-bottom:0.6rem;">
                        <h4 style="margin:0;">{day.theme}</h4>
                        <span class="tag-pill">Day Spend: ~{active_req.currency} {day.day_estimated_cost:,.2f}</span>
                    </div>
                """, unsafe_allow_html=True)
                
                # Clean vertical timeline
                for act in day.activities:
                    st.markdown(f"**{act.time_slot}:** {act.activity_name} — {act.description}  \n<span style='font-size:0.82rem; opacity:0.8;'>📍 {act.location} &nbsp;|&nbsp; ~{active_req.currency} {act.estimated_cost:,.2f} &nbsp;|&nbsp; 🚶 {act.transport_suggestion}</span>", unsafe_allow_html=True)
                
                # Meals line
                meals = day.meals_recommendation
                st.markdown(f"<div style='margin-top:0.6rem; font-size:0.86rem; opacity:0.85;'>🍽️ <b>Dining:</b> {meals.get('breakfast', 'Cafe')} (Breakfast) &nbsp;•&nbsp; {meals.get('lunch', 'Bistro')} (Lunch) &nbsp;•&nbsp; {meals.get('dinner', 'Dinner')} (Dinner)</div>", unsafe_allow_html=True)
                st.markdown("</div>", unsafe_allow_html=True)

    # -------------------------------------------------------------------------
    # TAB 2: SIGHTS & STAYS
    # -------------------------------------------------------------------------
    with tab_sights:
        col_s1, col_s2 = st.columns([1.1, 1])
        
        with col_s1:
            st.markdown("<h4 style='color:#EA580C;'>Recommended Attractions</h4>", unsafe_allow_html=True)
            for attr in state.get("attractions", []):
                st.markdown(f"""
                <div class="clean-card">
                    <div style="display:flex; justify-content:space-between;">
                        <b style="font-size:0.95rem;">{attr.name}</b>
                        <span class="tag-pill">Ticket: ~{active_req.currency} {attr.estimated_cost:,.2f}</span>
                    </div>
                    <p style="font-size:0.88rem; margin:0.35rem 0; opacity:0.9;">{attr.description}</p>
                    <span style="font-size:0.78rem; opacity:0.75;">Category: {attr.category} &nbsp;•&nbsp; Best: {attr.best_time} &nbsp;•&nbsp; ~{attr.duration_hours}h</span>
                </div>
                """, unsafe_allow_html=True)
                
        with col_s2:
            st.markdown("<h4 style='color:#EA580C;'>Accommodation & Transit</h4>", unsafe_allow_html=True)
            accom = state.get("accommodation")
            transit = state.get("transportation")
            
            if accom:
                st.markdown(f"""
                <div class="clean-card">
                    <span class="tag-pill">Lodging</span>
                    <h4 style="margin-top:0.4rem;">{accom.name}</h4>
                    <p style="font-size:0.88rem; margin-bottom:0.3rem;"><b>Neighborhood:</b> {accom.location} &nbsp;|&nbsp; <b>Tier:</b> {accom.type}</p>
                    <p style="font-size:0.88rem; margin-bottom:0.3rem;"><b>Nightly Rate:</b> {active_req.currency} {accom.price_per_night:,.2f} &nbsp;|&nbsp; <b>Total:</b> {active_req.currency} {accom.total_price:,.2f}</p>
                    <p style="font-size:0.82rem; opacity:0.75; margin-bottom:0;">Amenities: {', '.join(accom.amenities)}</p>
                </div>
                """, unsafe_allow_html=True)
                
            if transit:
                st.markdown(f"""
                <div class="clean-card">
                    <span class="tag-pill">Transportation</span>
                    <h4 style="margin-top:0.4rem;">{transit.transit_mode}</h4>
                    <p style="font-size:0.88rem; margin-bottom:0.3rem;"><b>Daily Transit:</b> ~{active_req.currency} {transit.daily_cost_per_person:,.2f}/person &nbsp;|&nbsp; <b>Airport Transfer:</b> ~{active_req.currency} {transit.airport_transfer_cost:,.2f}</p>
                    <p style="font-size:0.88rem; margin-bottom:0.3rem;"><b>Total Transit Cost:</b> {active_req.currency} {transit.total_transit_cost:,.2f}</p>
                    <p style="font-size:0.82rem; opacity:0.75; margin-bottom:0;">Tip: {transit.tips[0] if transit.tips else 'Use local transit passes'}</p>
                </div>
                """, unsafe_allow_html=True)

    # -------------------------------------------------------------------------
    # TAB 3: BUDGET & EXPENSES
    # -------------------------------------------------------------------------
    with tab_expenses:
        col_b1, col_b2 = st.columns([1.1, 1])
        
        with col_b1:
            st.markdown("<h4 style='color:#EA580C;'>Itemized Expense Breakdown</h4>", unsafe_allow_html=True)
            st.markdown(f"""
            <div class="clean-card">
                <table style="width:100%; border-collapse:collapse; font-size:0.92rem;">
                    <tr><td style="padding:6px 0;">Lodging ({active_req.duration_days} nights):</td><td style="text-align:right; font-weight:700;">{active_req.currency} {expense.accommodation_total:,.2f}</td></tr>
                    <tr><td style="padding:6px 0;">Dining & Meals:</td><td style="text-align:right; font-weight:700;">{active_req.currency} {expense.food_total:,.2f}</td></tr>
                    <tr><td style="padding:6px 0;">Local Transit & Transfers:</td><td style="text-align:right; font-weight:700;">{active_req.currency} {expense.transport_total:,.2f}</td></tr>
                    <tr><td style="padding:6px 0;">Attractions & Tickets:</td><td style="text-align:right; font-weight:700;">{active_req.currency} {expense.attractions_total:,.2f}</td></tr>
                    <tr><td style="padding:6px 0;">Emergency Reserve (8%):</td><td style="text-align:right; font-weight:700;">{active_req.currency} {expense.miscellaneous_buffer:,.2f}</td></tr>
                    <tr style="border-top:1px solid rgba(234,88,12,0.3);"><td style="padding:8px 0; font-weight:700;">Total Estimated Spend:</td><td style="text-align:right; font-weight:700; color:#EA580C;">{active_req.currency} {expense.total_estimated_cost:,.2f}</td></tr>
                    <tr><td style="padding:5px 0;">Target Budget:</td><td style="text-align:right; font-weight:700;">{active_req.currency} {expense.user_budget:,.2f}</td></tr>
                    <tr><td style="padding:5px 0; font-weight:700;">Remaining Balance (Surplus):</td><td style="text-align:right; font-weight:700; color:#10B981;">{'+' if expense.variance >= 0 else ''}{active_req.currency} {expense.variance:,.2f}</td></tr>
                </table>
                <div style="margin-top:0.7rem; font-size:0.85rem; opacity:0.85;">Budget Utilization: <b>{expense.budget_utilization_pct}%</b></div>
            </div>
            """, unsafe_allow_html=True)

            # Live API Facts (Clean minimal card)
            st.markdown("""
            <div class="clean-card">
                <span class="tag-live">Verified External Data</span>
            """, unsafe_allow_html=True)
            if weather_info.get("status") == "success":
                st.write(f"🌡️ **Current Weather:** {weather_info.get('current_temp_c')}°C, {weather_info.get('condition')} ({weather_info.get('city_resolved')})")
            if currency_info:
                st.write(f"💱 **Exchange Rate:** 1 {currency_info.get('base')} = {currency_info.get('rate')} {currency_info.get('target')}")
            st.markdown("</div>", unsafe_allow_html=True)
            
        with col_b2:
            st.markdown("<h4 style='color:#EA580C;'>Visual Spend Distribution</h4>", unsafe_allow_html=True)
            expense_data = {
                "Category": ["Lodging", "Dining", "Transit", "Sights", "Buffer"],
                "Amount": [
                    expense.accommodation_total,
                    expense.food_total,
                    expense.transport_total,
                    expense.attractions_total,
                    expense.miscellaneous_buffer
                ]
            }
            df_exp = pd.DataFrame(expense_data)
            st.bar_chart(df_exp.set_index("Category"), color="#EA580C")

    # -------------------------------------------------------------------------
    # TAB 4: TRAVEL STYLES & AI LOGIC (Tree of Thoughts & ReAct)
    # -------------------------------------------------------------------------
    with tab_ai:
        st.markdown("<h4 style='color:#EA580C;'>Tree of Thoughts: 3 Evaluated Travel Styles</h4>", unsafe_allow_html=True)
        st.caption("Compare the three alternative itineraries generated and scored across Budget, Interests, Duration, and Convenience:")
        
        col_tot1, col_tot2, col_tot3 = st.columns(3)
        branch_order = ["budget_friendly", "balanced", "experience_focused"]
        tot_cols = [col_tot1, col_tot2, col_tot3]
        
        for idx, bid in enumerate(branch_order):
            branch = tot_branches.get(bid)
            if not branch:
                continue
            with tot_cols[idx]:
                is_sel = (bid == selected_branch_id)
                border_style = "2px solid #EA580C" if is_sel else "1px solid rgba(234,88,12,0.25)"
                
                st.markdown(f"""
                <div class="clean-card" style="border:{border_style};">
                    <span class="tag-pill">{'SELECTED' if is_sel else 'ALTERNATIVE'}</span>
                    <h4 style="margin-top:0.4rem; font-size:1.05rem;">{branch.name}</h4>
                    <p style="font-size:0.9rem; margin-bottom:0.4rem;"><b>Est. Spend:</b> {active_req.currency} {branch.total_estimated_cost:,.2f}</p>
                    <p style="font-size:0.85rem; opacity:0.85; margin-bottom:0.5rem;">Score: <b>{branch.composite_score} / 10</b></p>
                </div>
                """, unsafe_allow_html=True)
                
                if st.button(f"Switch to {branch.name.split('(')[0]}", key=f"tot_sw_{bid}", disabled=is_sel):
                    state["selected_tot_branch"] = bid
                    state["itinerary"] = branch.itinerary
                    state["expense_breakdown"] = branch.expense_breakdown
                    st.session_state.plan_state = state
                    st.rerun()

        # Telemetry & Agent Grading Accordions
        st.write("")
        with st.expander("🔍 Inspect Agent Execution Trace (Task Decomposition & ReAct)"):
            st.markdown("<b>Technique A: 6 Decomposed Sub-Tasks</b>", unsafe_allow_html=True)
            for s in state.get("task_decomposition_steps", []):
                st.caption(f"• **Step {s.get('step')} ({s.get('name')}):** {s.get('summary')}")
                
            st.markdown("<br><b>Technique C: ReAct Reason-Act-Observe Cycles</b>", unsafe_allow_html=True)
            for r in state.get("react_steps", []):
                st.caption(f"• **Step {r.step_number} [{r.action}]:** {r.thought} ➔ *Obs:* {r.observation}")
                
            st.markdown("<br><b>Technique B: Prompt Chaining Flow</b>", unsafe_allow_html=True)
            for c in state.get("chain_stage_logs", []):
                st.caption(f"• **{c.get('title')}:** {c.get('output_summary')}")

else:
    st.info("👈 Enter your destination and budget in the sidebar, then click **'Generate Plan'**.")
