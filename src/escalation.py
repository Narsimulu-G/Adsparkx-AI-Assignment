import json
import logging
from typing import List, Dict, Any, Tuple
from src.config import CONFIDENCE_THRESHOLD, SENSITIVE_KEYWORDS, MAX_TURNS_FRUSTRATED
from src.llm_client import generate_text

logger = logging.getLogger(__name__)

HANDOFF_EXTRACTION_PROMPT = """You are a support supervisor. Review the following conversation history and extract details to create a human support agent handoff summary.

Conversation History:
{history}

Identify:
1. "issue": A brief 1-sentence summary of the customer's core problem.
2. "attempted_steps": A JSON array of strings indicating actions the customer or bot already tried, or steps mentioned in the conversation (e.g., "Tried resetting password", "Cleared browser cache"). If none, output an empty list.
3. "recommendation": A brief recommendation for the human agent's next steps to resolve this issue based on policies or context (e.g. "Verify database status and whitelist IP").

Output strictly as a JSON object with these keys:
{{
  "issue": "string",
  "attempted_steps": ["step1", "step2", ...],
  "recommendation": "string"
}}
"""

def evaluate_escalation_rules(
    query: str,
    retrieved_docs: List[Dict[str, Any]],
    persona: str,
    sentiment: str,
    history: List[Dict[str, str]],
    consecutive_frustrated_turns: int = 0
) -> Tuple[bool, str]:
\
\
       
    query_lower = query.lower()
    
    human_keywords = ["human", "agent", "representative", "real person", "support person", "chat with person", "call me"]
    if any(keyword in query_lower for keyword in human_keywords):
        return True, "User explicitly requested a human support agent."

    if any(keyword in query_lower for keyword in SENSITIVE_KEYWORDS):
        return True, "Triggered by sensitive account, billing, or legal keywords."

    max_confidence = 0.0
    if retrieved_docs:
        max_confidence = max(doc.get("confidence_score", 0.0) for doc in retrieved_docs)
        
    if max_confidence < CONFIDENCE_THRESHOLD:
        return True, f"Retrieval confidence ({max_confidence:.2f}) is below the threshold ({CONFIDENCE_THRESHOLD:.2f})."

    if consecutive_frustrated_turns >= MAX_TURNS_FRUSTRATED:
        return True, f"User remained frustrated over {consecutive_frustrated_turns} consecutive turns."

    return False, ""

def generate_handoff_summary(
    persona: str,
    retrieved_docs: List[Dict[str, Any]],
    history: List[Dict[str, str]]
) -> Dict[str, Any]:
\
\
       
    history_lines = []
    for turn in history:
        role = "Customer" if turn.get("role") == "user" else "Agent"
        history_lines.append(f"{role}: {turn.get('content')}")
    history_str = "\n".join(history_lines)
    
    issue = "Customer needs assistance with an undocumented issue."
    attempted_steps = []
    recommendation = "Investigate the customer's account logs."
    
    try:
                                     
        prompt = HANDOFF_EXTRACTION_PROMPT.format(history=history_str)
        response_text = generate_text(prompt=prompt, json_mode=True)
        
        extracted = json.loads(response_text)
        issue = extracted.get("issue", issue)
        attempted_steps = extracted.get("attempted_steps", attempted_steps)
        recommendation = extracted.get("recommendation", recommendation)
    except Exception as e:
        logger.error(f"Error extracting handoff details: {e}")
        
    docs_used = list(set([doc.get("source", "unknown") for doc in retrieved_docs]))
    if not docs_used:
        docs_used = ["No documents found in knowledge base"]

    handoff = {
        "persona": persona,
        "issue": issue,
        "documents_used": docs_used,
        "attempted_steps": attempted_steps,
        "recommendation": recommendation
    }
    
    return handoff
