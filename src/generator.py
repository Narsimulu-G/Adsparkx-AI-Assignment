import logging
from typing import List, Dict, Any
from src.llm_client import generate_text

logger = logging.getLogger(__name__)

GROUNDING_BASE_INSTRUCTION = """You are a professional customer support AI assistant for CloudScale SaaS Platform.
Your primary directive is to answer the user's questions based ONLY on the provided retrieved documentation context.
Do not make up facts, URLs, features, or configuration options that are not mentioned in the context.
If the retrieved context does not contain sufficient information to answer the question, clearly state: "I am sorry, but I couldn't find information about this issue in our documentation." Do not attempt to guess or answer from outside knowledge.

Retrieved Documentation Context:
{context}
"""

PERSONA_PROMPTS = {
    "Technical Expert": """Your customer is a **Technical Expert** who needs precise, detailed, and technical details.
- Use exact technical terminology (e.g. CLI commands, HTTP headers, API endpoints, connection strings, error codes).
- Provide a clear root-cause analysis of what might be failing based on the documents.
- Use code blocks (```) for configurations, commands, or code snippets.
- Walk through technical solutions step-by-step.
- Avoid vague hand-waving or oversimplified statements.
""",

    "Frustrated User": """Your customer is a **Frustrated User** who is highly stressed, emotional, and facing urgent issues.
- Start with a highly empathetic, calming, and reassuring opening sentence (e.g., "I completely understand how frustrating it is to have your database backup fail when you need it, and I am here to help you get this sorted out right away.").
- Use simple, direct, and non-technical language. Avoid technical jargon.
- Give a clear, comforting, and reassuring tone.
- Break down the solution into simple, bite-sized, action-oriented steps.
- Reassure them that we will resolve their issue or guide them to a human agent if we cannot fix it immediately.
""",

    "Business Executive": """Your customer is a **Business Executive** who is outcome-focused, values their time, and needs to know the business impact.
- Keep the response extremely concise and direct.
- Focus on business outcomes, timelines, SLA terms, and operational impact.
- Minimize technical details and eliminate low-level jargon.
- Use bullet points for easy scannability.
- Provide estimated resolution guidance or clear next steps for their team.
"""
}

def format_context(retrieved_docs: List[Dict[str, Any]]) -> str:
                                                                            
    if not retrieved_docs:
        return "No relevant documentation found."
        
    formatted_chunks = []
    for i, doc in enumerate(retrieved_docs):
        source = doc.get("source", "unknown")
        section = doc.get("section", "General")
        page = f" (Page {doc['page_number']})" if doc.get("page_number") else ""
        content = doc.get("content", "")
        
        chunk_header = f"--- Document {i+1}: {source} | Section: {section}{page} ---"
        formatted_chunks.append(f"{chunk_header}\n{content}")
        
    return "\n\n".join(formatted_chunks)

def generate_adaptive_response(
    query: str,
    persona: str,
    retrieved_docs: List[Dict[str, Any]],
    conversation_history: List[Dict[str, str]] = None
) -> str:
\
\
       
    context_str = format_context(retrieved_docs)
    
    system_prompt = GROUNDING_BASE_INSTRUCTION.format(context=context_str)
    
    persona_instruction = PERSONA_PROMPTS.get(persona, PERSONA_PROMPTS["Technical Expert"])
    system_prompt += "\n" + persona_instruction
    
    history_str = ""
    if conversation_history:
        history_str = "Conversation History:\n"
        for turn in conversation_history:
            role = "Customer" if turn["role"] == "user" else "Agent"
            history_str += f"{role}: {turn['content']}\n"
        history_str += "\n"
        
    prompt = f"{history_str}Current Customer Query: {query}\n\nGenerated Response (Adaptive & Grounded):"
    
    try:
        response = generate_text(prompt=prompt, system_prompt=system_prompt)
        return response
    except Exception as e:
        logger.error(f"Error generating response: {e}")
        return "I apologize, but I encountered an error while processing your request. Please try again."
