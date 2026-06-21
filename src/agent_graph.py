from typing import TypedDict, List, Dict, Any, Tuple
from langgraph.graph import StateGraph, END

from src.persona import analyze_user_message
from src.retrieval import retrieve_relevant_chunks
from src.generator import generate_adaptive_response
from src.escalation import evaluate_escalation_rules, generate_handoff_summary

class AgentState(TypedDict):
            
    query: str
    history: List[Dict[str, str]]
    consecutive_frustrated_turns: int
    
    persona: str
    sentiment: str
    urgency_level: str
    reasoning: str
    
    retrieved_docs: List[Dict[str, Any]]
    
    is_escalated: bool
    escalation_reason: str
    handoff_summary: Dict[str, Any]
    
    response: str

def analyze_message_node(state: AgentState) -> Dict[str, Any]:
                                                                      
    query = state["query"]
                                                 
    history_lines = []
    for turn in state["history"][-4:]:                               
        role = "Customer" if turn["role"] == "user" else "Agent"
        history_lines.append(f"{role}: {turn['content']}")
    history_context = "\n".join(history_lines)
    
    analysis = analyze_user_message(query, history_context)
    return {
        "persona": analysis.get("persona", "Technical Expert"),
        "sentiment": analysis.get("sentiment", "Neutral"),
        "urgency_level": analysis.get("urgency_level", "medium"),
        "reasoning": analysis.get("reasoning", "")
    }

def retrieve_docs_node(state: AgentState) -> Dict[str, Any]:
                                                                       
    query = state["query"]
    docs = retrieve_relevant_chunks(query, k=3)
    return {"retrieved_docs": docs}

def evaluate_escalation_node(state: AgentState) -> Dict[str, Any]:
                                                                                             
    query = state["query"]
    retrieved_docs = state["retrieved_docs"]
    persona = state["persona"]
    sentiment = state["sentiment"]
    history = state["history"]
    
    temp_consecutive = state["consecutive_frustrated_turns"]
    if persona == "Frustrated User" or sentiment == "Negative":
        temp_consecutive += 1
    else:
        temp_consecutive = 0
        
    is_escalated, reason = evaluate_escalation_rules(
        query=query,
        retrieved_docs=retrieved_docs,
        persona=persona,
        sentiment=sentiment,
        history=history,
        consecutive_frustrated_turns=temp_consecutive
    )
    
    return {
        "is_escalated": is_escalated,
        "escalation_reason": reason
    }

def generate_response_node(state: AgentState) -> Dict[str, Any]:
                                                                             
    query = state["query"]
    persona = state["persona"]
    retrieved_docs = state["retrieved_docs"]
    history = state["history"]
    
    response = generate_adaptive_response(
        query=query,
        persona=persona,
        retrieved_docs=retrieved_docs,
        conversation_history=history
    )
    return {"response": response}

def generate_handoff_node(state: AgentState) -> Dict[str, Any]:
                                                                                         
    persona = state["persona"]
    retrieved_docs = state["retrieved_docs"]
                                                                
    current_history = list(state["history"])
    current_history.append({"role": "user", "content": state["query"]})
    
    handoff = generate_handoff_summary(
        persona=persona,
        retrieved_docs=retrieved_docs,
        history=current_history
    )
    
    escalation_reason = state.get("escalation_reason", "Manual escalation triggered.")
    
    response = (
        "🚨 **Human Escalation Triggered** 🚨\n\n"
        f"I apologize, but this issue requires the assistance of a human support representative. "
        f"I have compiled your case details and transferred them to our support team.\n\n"
        f"*Reason: {escalation_reason}*"
    )
    
    return {
        "handoff_summary": handoff,
        "response": response
    }

def router_edge(state: AgentState) -> str:
                                                                                 
    if state["is_escalated"]:
        return "generate_handoff"
    return "generate_response"

workflow = StateGraph(AgentState)

workflow.add_node("analyze_message", analyze_message_node)
workflow.add_node("retrieve_docs", retrieve_docs_node)
workflow.add_node("evaluate_escalation", evaluate_escalation_node)
workflow.add_node("generate_response", generate_response_node)
workflow.add_node("generate_handoff", generate_handoff_node)

workflow.set_entry_point("analyze_message")
workflow.add_edge("analyze_message", "retrieve_docs")
workflow.add_edge("retrieve_docs", "evaluate_escalation")

workflow.add_conditional_edges(
    "evaluate_escalation",
    router_edge,
    {
        "generate_response": "generate_response",
        "generate_handoff": "generate_handoff"
    }
)

workflow.add_edge("generate_response", END)
workflow.add_edge("generate_handoff", END)

agent_graph = workflow.compile()

def run_agent_workflow(
    query: str,
    history: List[Dict[str, str]],
    consecutive_frustrated_turns: int
) -> Dict[str, Any]:
\
\
\
       
    initial_state: AgentState = {
        "query": query,
        "history": history,
        "consecutive_frustrated_turns": consecutive_frustrated_turns,
        "persona": "Technical Expert",
        "sentiment": "Neutral",
        "urgency_level": "medium",
        "reasoning": "",
        "retrieved_docs": [],
        "is_escalated": False,
        "escalation_reason": "",
        "handoff_summary": {},
        "response": ""
    }
    
    final_state = agent_graph.invoke(initial_state)
    return final_state
