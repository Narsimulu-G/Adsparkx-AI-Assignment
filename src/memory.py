from typing import List, Dict, Any

class ChatSession:
\
\
       
    def __init__(self):
        self.history: List[Dict[str, str]] = []                                                          
        self.personas: List[str] = []                                                    
        self.sentiments: List[str] = []                                                    
        self.retrieved_docs_history: List[List[Dict[str, Any]]] = []                                  
        self.consecutive_frustrated_turns: int = 0
        self.is_escalated: bool = False
        self.escalation_reason: str = ""
        self.handoff_summary: Dict[str, Any] = {}

    def add_user_message(self, message: str):
                                           
        self.history.append({"role": "user", "content": message})

    def add_agent_message(self, message: str):
                                                
        self.history.append({"role": "assistant", "content": message})

    def update_analysis(self, persona: str, sentiment: str, docs: List[Dict[str, Any]]):
\
\
\
           
        self.personas.append(persona)
        self.sentiments.append(sentiment)
        self.retrieved_docs_history.append(docs)
        
        if persona == "Frustrated User" or sentiment == "Negative":
            self.consecutive_frustrated_turns += 1
        else:
                                                                  
            self.consecutive_frustrated_turns = 0

    def trigger_escalation(self, reason: str, handoff: Dict[str, Any]):
                                                   
        self.is_escalated = True
        self.escalation_reason = reason
        self.handoff_summary = handoff

    def get_formatted_history(self) -> List[Dict[str, str]]:
                                               
        return self.history

    def get_history_as_text(self) -> str:
                                                               
        text = ""
        for turn in self.history:
            role = "Customer" if turn["role"] == "user" else "Agent"
            text += f"{role}: {turn['content']}\n"
        return text

    def clear(self):
                                      
        self.history = []
        self.personas = []
        self.sentiments = []
        self.retrieved_docs_history = []
        self.consecutive_frustrated_turns = 0
        self.is_escalated = False
        self.escalation_reason = ""
        self.handoff_summary = {}
