import os
import sys
import json
from pathlib import Path

if sys.platform.startswith("win"):
    sys.stdout.reconfigure(encoding='utf-8')
    sys.stderr.reconfigure(encoding='utf-8')

sys.path.append(str(Path(__file__).resolve().parent.parent))

from src.config import GEMINI_API_KEY, OPENAI_API_KEY, LLM_PROVIDER
from src.ingestion import build_vector_store
from src.retrieval import get_vector_store
from src.agent_graph import run_agent_workflow
from src.memory import ChatSession

def print_separator(char="=", length=80):
    print("\n" + char * length + "\n")

def run_single_query(session: ChatSession, query: str):
    print(f"💬 Customer: {query}")

    result = run_agent_workflow(
        query=query,
        history=session.history,
        consecutive_frustrated_turns=session.consecutive_frustrated_turns
    )
    
    persona = result["persona"]
    sentiment = result["sentiment"]
    is_escalated = result["is_escalated"]
    escalation_reason = result["escalation_reason"]
    retrieved_docs = result["retrieved_docs"]
    response = result["response"]
    handoff_summary = result["handoff_summary"]
    
    session.add_user_message(query)
    session.update_analysis(persona, sentiment, retrieved_docs)
    session.add_agent_message(response)
    
    if is_escalated:
        session.trigger_escalation(escalation_reason, handoff_summary)
        
    print(f"Agent Intelligence:")
    print(f"  * Persona Detected : {persona}")
    print(f"  * Sentiment        : {sentiment} (Urgency: {result.get('urgency_level', 'medium')})")
    print(f"  * Escalated?       : {'YES [!] ' if is_escalated else 'NO [ok]'}")
    if is_escalated:
        print(f"  * Escalation Reason: {escalation_reason}")
        
    if retrieved_docs:
        print(f"  * Retrieved Sources:")
        for idx, doc in enumerate(retrieved_docs):
            src = doc["source"]
            section = doc["section"]
            page = f" (Page {doc['page_number']})" if doc.get("page_number") else ""
            score = doc["confidence_score"]
            print(f"    [{idx+1}] {src} -> {section}{page} [Confidence: {score:.2f}]")
    else:
        print(f"  * Retrieved Sources: None")
        
    print(f"\nResponse:")
    print(response)
    
    if is_escalated and handoff_summary:
        print(f"\nStructured Human Handoff Summary (JSON):")
        print(json.dumps(handoff_summary, indent=2))
        
    return result

def run_test_suite():
    print_separator("=")
    print("RUNNING AUTOMATED SCENARIO TEST SUITE")
    print_separator("=")
    
    if get_vector_store() is None:
        print("Vector database index not found. Building it now...")
        success = build_vector_store()
        if not success:
            print("Failed to build vector store. Exiting.")
            return

    test_queries = [
        (
            "Technical Expert Scenario",
            "Can you explain the API authentication failure and how to configure custom HTTP headers?"
        ),
        (
            "Business Executive Scenario",
            "How does the service outage affect our SLA compliance uptime, and what are the financial service credits?"
        ),
        (
            "Frustrated User Scenario",
            "I've tried resetting my database backup three times and it keeps failing! This is extremely urgent!"
        ),
        (
            "Billing/Account Sensitive Escalation Scenario",
            "I want to close my account and cancel my subscription immediately because of a billing dispute!"
        ),
        (
            "Unrelated Topic (Low Confidence) Escalation Scenario",
            "How do I bake a chocolate chip cookie?"
        )
    ]
    
    for title, query in test_queries:
        session = ChatSession()
        print_separator("-")
        print(f"TEST: {title}")
        print_separator("-")
        run_single_query(session, query)
        
    print_separator("=")
    print("TEST SUITE COMPLETED")
    print_separator("=")

def run_interactive_chatbot():
    print_separator("=")
    print("INTERACTIVE CUSTOMER SUPPORT CHATBOT")
    print("Type 'exit' or 'quit' to end the session. Type 'reset' to clear history.")
    print_separator("=")
    
    if not GEMINI_API_KEY and not OPENAI_API_KEY:
                                           
        from src.config import GROQ_API_KEY, OPENROUTER_API_KEY
        if not GROQ_API_KEY and not OPENROUTER_API_KEY:
            print("WARNING: No LLM API keys found in environment variables.")
            print("The agent requires an LLM key to classify personas and generate responses.")
            print("Please check your .env configuration.")
            print_separator("-")
        
    if get_vector_store() is None:
        print("Vector database index not found. Building it now...")
        success = build_vector_store()
        if not success:
            print("Failed to build vector store. Exiting.")
            return
            
    session = ChatSession()
    
    while True:
        try:
            if session.is_escalated:
                print_separator("!")
                print("SESSION ESCALATED TO HUMAN AGENT. Bot is muted.")
                print("To start a new session, type 'reset'. To exit, type 'exit'.")
                print_separator("!")
                
            query = input("\nCustomer: ").strip()
            
            if not query:
                continue
                
            if query.lower() in ['exit', 'quit']:
                print("Goodbye!")
                break
                
            if query.lower() == 'reset':
                session.clear()
                print("Session history and escalation state reset.")
                continue
                
            if session.is_escalated:
                                                                                 
                print("Support Agent (Human) is reviewing your ticket...")
                continue
                
            run_single_query(session, query)
            
        except KeyboardInterrupt:
            print("\nGoodbye!")
            break
        except Exception as e:
            print(f"\nAn error occurred: {e}")

if __name__ == "__main__":
                                                                                                  
    if len(sys.argv) > 1 and sys.argv[1] == "--test":
        run_test_suite()
    else:
        run_interactive_chatbot()
