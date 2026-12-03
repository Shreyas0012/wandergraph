"""
Configuration module for the AI Travel Planning Agent.
Handles environment variables for Gemini API keys and default parameters.
"""

import os
from typing import Optional
from dotenv import load_dotenv

# Load local .env if available
load_dotenv()

def get_gemini_api_key() -> Optional[str]:
    """
    Retrieve Gemini API key from GEMINI_API_KEY or GOOGLE_API_KEY environment variables.
    """
    return os.environ.get("GEMINI_API_KEY") or os.environ.get("GOOGLE_API_KEY")

DEFAULT_MODEL = "gemini-2.0-flash"
SUPPORTED_MODELS = [
    "gemini-2.0-flash",
    "gemini-1.5-flash",
    "gemini-1.5-pro"
]

SUPPORTED_CURRENCIES = ["USD", "EUR", "GBP", "INR", "JPY", "AUD", "CAD", "SGD", "AED"]

POPULAR_INTERESTS = [
    "Culture & History",
    "Gastronomy & Food",
    "Nature & Wildlife",
    "Adventure & Outdoors",
    "Relaxation & Wellness",
    "Shopping & Markets",
    "Nightlife & Entertainment",
    "Photography & Landmarks"
]

ACCOMMODATION_TIERS = [
    "Budget / Hostel",
    "Comfort / 3-Star Hotel",
    "Boutique Hotel",
    "Luxury / 5-Star Resort"
]
