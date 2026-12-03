"""
Gemini API Service helper.
Supports google-genai and langchain-google-genai with structured prompt execution
and graceful fallback handling.
"""

import os
import json
from typing import Optional, Dict, Any, List
from .config import get_gemini_api_key, DEFAULT_MODEL

def call_gemini_text(
    prompt: str,
    system_instruction: Optional[str] = None,
    api_key: Optional[str] = None,
    model_name: str = DEFAULT_MODEL,
    temperature: float = 0.4
) -> Optional[str]:
    """
    Execute a prompt against Gemini API using the official google-genai SDK or langchain.
    Returns response string if successful, None if API key missing or on failure.
    """
    key = api_key or get_gemini_api_key()
    if not key:
        return None

    # Try official google.genai client first
    try:
        from google import genai
        from google.genai import types
        
        client = genai.Client(api_key=key)
        config = types.GenerateContentConfig(
            temperature=temperature,
            system_instruction=system_instruction if system_instruction else None
        )
        response = client.models.generate_content(
            model=model_name,
            contents=prompt,
            config=config
        )
        if response and response.text:
            return response.text
    except Exception as e:
        # Fallback to langchain_google_genai if google-genai encountered an issue
        try:
            from langchain_google_genai import ChatGoogleGenerativeAI
            llm = ChatGoogleGenerativeAI(
                model=model_name,
                google_api_key=key,
                temperature=temperature
            )
            messages = []
            if system_instruction:
                messages.append(("system", system_instruction))
            messages.append(("human", prompt))
            res = llm.invoke(messages)
            if res and res.content:
                return str(res.content)
        except Exception as inner_e:
            print(f"Gemini API invocation error: {e} | {inner_e}")
            return None

    return None

def parse_json_from_llm(text: str) -> Optional[Dict[str, Any]]:
    """
    Safely extract and parse JSON from LLM markdown code blocks or raw text.
    """
    if not text:
        return None
    cleaned = text.strip()
    if "```json" in cleaned:
        cleaned = cleaned.split("```json")[1].split("```")[0].strip()
    elif "```" in cleaned:
        cleaned = cleaned.split("```")[1].split("```")[0].strip()
        
    try:
        return json.loads(cleaned)
    except Exception:
        # Try finding outermost { ... }
        start = cleaned.find("{")
        end = cleaned.rfind("}")
        if start != -1 and end != -1 and end > start:
            try:
                return json.loads(cleaned[start:end+1])
            except Exception:
                pass
    return None
