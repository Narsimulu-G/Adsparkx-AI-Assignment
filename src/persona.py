import json
import logging
from src.llm_client import generate_text

logger = logging.getLogger(__name__)

PERSONA_SYSTEM_PROMPT = """You are an expert customer communication analyst. Your job is to classify incoming customer support messages into one of the three standard customer personas, analyze their sentiment, and evaluate their level of urgency.

The three target personas are:
1. "Technical Expert"
   - Characteristics: Uses technical terminology, queries about specific error logs, API requests, parameters, configuration, database connectivity, or codebase details. Prefers deep technical root-cause explanations.
   - Example: "Can you explain the API authentication failure and provide error details?"

2. "Frustrated User"
   - Characteristics: Emotional language, capitalized words expressing anger, multiple exclamation marks, repetitive complaints, urgency, complaining about how long it is taking or how many things failed.
   - Example: "I've tried everything and nothing works! Fix this now!"

3. "Business Executive"
   - Characteristics: Outcome-focused, business impact oriented (e.g. costs, operational delays, SLA breaches, customer loss), concise communication, avoiding unnecessary technical detail, asking for timelines or business resolution.
   - Example: "How does this issue impact operations and when will it be resolved?"

Your analysis MUST be returned strictly as a JSON object with the following keys:
{
  "persona": "Technical Expert" | "Frustrated User" | "Business Executive",
  "sentiment": "Positive" | "Neutral" | "Negative",
  "urgency_level": "high" | "medium" | "low",
  "reasoning": "A concise one-sentence justification for the classification."
}

Ensure you output ONLY valid JSON.
"""

def analyze_user_message(message: str, history_context: str = "") -> dict:
\
\
       
    prompt = f"User message to analyze:\n\"\"\"\n{message}\n\"\"\""
    if history_context:
        prompt = f"Conversation History Context:\n{history_context}\n\n{prompt}"
        
    try:
        response_text = generate_text(
            prompt=prompt,
            system_prompt=PERSONA_SYSTEM_PROMPT,
            json_mode=True
        )
        
        result = json.loads(response_text)
        
        allowed_personas = ["Technical Expert", "Frustrated User", "Business Executive"]
        if result.get("persona") not in allowed_personas:
                                                                      
            result["persona"] = "Technical Expert" if "error" in message.lower() or "api" in message.lower() else "Business Executive" if "sla" in message.lower() else "Frustrated User"
            
        allowed_sentiments = ["Positive", "Neutral", "Negative"]
        if result.get("sentiment") not in allowed_sentiments:
            result["sentiment"] = "Neutral"
            
        return result
        
    except Exception as e:
        logger.error(f"Error analyzing user message: {e}")
                          
        return {
            "persona": "Technical Expert",
            "sentiment": "Neutral",
            "urgency_level": "medium",
            "reasoning": "Fallback classification due to processing error."
        }
