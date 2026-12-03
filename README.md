# AI-Based Travel Planning Agent (WanderGraph)

An autonomous AI Travel Planning Agent built with **Python**, **Streamlit**, **Gemini API**, and **LangGraph**.

The application orchestrates four mandatory AI techniques within a stateful graph to generate personalized day-wise itineraries, recommend attractions, accommodations, and transit, calculate itemized expenses, and dynamically adapt to changed preferences.

---

## 🌟 Key Architecture & Features

### 1. Four Mandatory AI Techniques
- **A. Task Decomposition**:
  The travel planning request is broken down into 6 discrete sub-tasks:
  1. *Destination Analysis* (vibe, seasonality, geographical clusters, cultural etiquette)
  2. *Attraction Discovery* (curation of top sights filtered by user interests)
  3. *Accommodation Recommendation* (lodging selection aligned with budget and party size)
  4. *Transportation Planning* (airport transfer and daily intra-city transit strategy)
  5. *Expense Estimation* (itemized calculations and budget compatibility check)
  6. *Itinerary Generation* (synthesis into day-wise schedules with Morning, Afternoon, and Evening activities)

- **B. Prompt Chaining**:
  Sequential prompts where each stage's output directly parameterizes the subsequent stage:
  - *Stage 1 (Destination Profile)* ➔ *Stage 2 (Curated Attractions)* ➔ *Stage 3 (Hospitality & Mobility)* ➔ *Stage 4 (Financial Model)* ➔ *Stage 5 (Master Itinerary)*.

- **C. ReAct (Reason - Act - Observe)**:
  An explicit agentic loop that reasons about requirements, selects an appropriate tool, executes it, observes the output, and determines the next step:
  - `tool_weather`: Queries live Open-Meteo REST API for current conditions and 3-day forecast.
  - `tool_currency`: Queries real-time foreign exchange rates.
  - `tool_destination_facts`: Queries Wikipedia REST API for verified encyclopedic background and coordinates.
  - `tool_budget_math`: Runs exact deterministic arithmetic to guarantee zero LLM hallucination on costs.

- **D. Tree of Thoughts (ToT)**:
  Generates three distinct alternative itineraries:
  1. *Budget-Friendly Explorer*
  2. *Balanced (Recommended)*
  3. *Experience-Focused (VIP)*
  
  Evaluates each alternative using an explicit multi-criterion scoring matrix:
  - **Budget Compatibility (35% weight)**
  - **Interests Alignment (30% weight)**
  - **Duration & Pacing Feasibility (15% weight)**
  - **Convenience & Comfort (20% weight)**
  
  Computes composite scores, details the decision rationale for the winning plan, and provides an interactive selector to toggle between branches.

---

### 2. Dynamic Itinerary Modification
Users can modify any of the following parameters at any time via the dynamic modification panel:
- **Budget**
- **Destination**
- **Travel duration**
- **Interests**
- **Accommodation preference**

The agent dynamically updates the plan, re-evaluates lodging and attractions, recalculates expenses, and displays a before-and-after financial delta.

---

### 3. Clear Distinction of Retrieved vs. Estimated Data
- 🟢 **Live Retrieved Data**: Clearly badged for real-time external REST APIs (Open-Meteo meteorological data, verified FX rates, official Wikipedia summaries).
- 🔵 **AI Projected Estimates**: Clearly badged for ticket prices, meals, and estimated accommodation costs.

---

## 🚀 Setup & Execution

### Prerequisites
- Python 3.10+
- (Optional) Gemini API Key (`GEMINI_API_KEY` or `GOOGLE_API_KEY`). If omitted, the agent runs in robust internal baseline mode without crashing.

### Installation
```bash
pip install -r requirements.txt
```

### Environment Configuration
Create a `.env` file in the root directory:
```env
GEMINI_API_KEY="your_api_key_here"
```
*(Or enter your key directly inside the Streamlit sidebar).*

### Launch Application
Use Python's module runner (recommended on Windows):
```powershell
python -m streamlit run app.py
```
Or simply run:
```powershell
.\run.ps1
# or
run.bat
```

---

## 📁 Project Structure

```
d:\APE_Jury\
├── app.py                      # Main Streamlit user interface
├── requirements.txt            # Project dependencies
├── README.md                   # System documentation
└── core/
    ├── __init__.py
    ├── config.py               # Env keys, default settings, and options
    ├── models.py               # Pydantic data schemas & LangGraph state
    ├── tools.py                # Live APIs (Weather, FX, Wiki) & budget math
    ├── gemini_service.py       # Gemini API client & JSON parsers
    ├── task_decomposition.py   # AI Technique A (6 sub-tasks)
    ├── prompt_chaining.py      # AI Technique B (5 sequential stages)
    ├── react_agent.py          # AI Technique C (Reason-Act-Observe loop)
    ├── tree_of_thoughts.py     # AI Technique D (3 branches & scoring matrix)
    ├── dynamic_modifier.py     # Dynamic adjustment & delta telemetry
    └── graph.py                # LangGraph StateGraph coordination
```
