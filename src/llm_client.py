import json
import logging
from src.config import LLM_PROVIDER, GEMINI_API_KEY, OPENAI_API_KEY, GROQ_API_KEY, OPENROUTER_API_KEY

logger = logging.getLogger(__name__)

def generate_text(prompt: str, system_prompt: str = None, json_mode: bool = False) -> str:
\
\
       
    if LLM_PROVIDER == "gemini":
        return _generate_gemini(prompt, system_prompt, json_mode)
    elif LLM_PROVIDER == "openai":
        return _generate_openai(prompt, system_prompt, json_mode)
    elif LLM_PROVIDER == "groq":
        return _generate_groq(prompt, system_prompt, json_mode)
    elif LLM_PROVIDER == "openrouter":
        return _generate_openrouter(prompt, system_prompt, json_mode)
    else:
        raise ValueError(f"Unsupported LLM provider: {LLM_PROVIDER}")

def _generate_gemini(prompt: str, system_prompt: str = None, json_mode: bool = False) -> str:
    if not GEMINI_API_KEY:
        raise ValueError("GEMINI_API_KEY is not set in the environment variables.")
    
    import google.generativeai as genai
    genai.configure(api_key=GEMINI_API_KEY)
    
    model_name = "gemini-1.5-flash"
    
    generation_config = {}
    if json_mode:
        generation_config["response_mime_type"] = "application/json"
        
    model = genai.GenerativeModel(
        model_name=model_name,
        system_instruction=system_prompt,
        generation_config=generation_config
    )
    
    try:
        response = model.generate_content(prompt)
        return response.text.strip()
    except Exception as e:
        logger.error(f"Gemini API Error: {e}")
                                             
        if json_mode:
            return json.dumps({
                "persona": "Technical Expert",
                "sentiment": "Neutral",
                "urgency_level": "medium",
                "reasoning": "Fallback due to API error."
            })
        return f"Error: Could not retrieve response from Gemini API. Details: {e}"

def _generate_openai(prompt: str, system_prompt: str = None, json_mode: bool = False) -> str:
    if not OPENAI_API_KEY:
        raise ValueError("OPENAI_API_KEY is not set in the environment variables.")
    
    from openai import OpenAI
    client = OpenAI(api_key=OPENAI_API_KEY)
    
    messages = []
    if system_prompt:
        messages.append({"role": "system", "content": system_prompt})
    messages.append({"role": "user", "content": prompt})
    
    model_name = "gpt-4o-mini"
    
    kwargs = {}
    if json_mode:
        kwargs["response_format"] = {"type": "json_object"}
        
    try:
        response = client.chat.completions.create(
            model=model_name,
            messages=messages,
            temperature=0.2,
            **kwargs
        )
        return response.choices[0].message.content.strip()
    except Exception as e:
        logger.error(f"OpenAI API Error: {e}")
        if json_mode:
            return json.dumps({
                "persona": "Technical Expert",
                "sentiment": "Neutral",
                "urgency_level": "medium",
                "reasoning": "Fallback due to API error."
            })
        return f"Error: Could not retrieve response from OpenAI API. Details: {e}"

def _generate_groq(prompt: str, system_prompt: str = None, json_mode: bool = False) -> str:
    if not GROQ_API_KEY:
        raise ValueError("GROQ_API_KEY is not set in the environment variables.")
    
    from openai import OpenAI
    client = OpenAI(
        base_url="https://api.groq.com/openai/v1",
        api_key=GROQ_API_KEY
    )
    
    messages = []
    if system_prompt:
        messages.append({"role": "system", "content": system_prompt})
    messages.append({"role": "user", "content": prompt})
    
    model_name = "llama-3.3-70b-versatile"
    
    kwargs = {}
    if json_mode:
        kwargs["response_format"] = {"type": "json_object"}
        
    try:
        response = client.chat.completions.create(
            model=model_name,
            messages=messages,
            temperature=0.2,
            **kwargs
        )
        return response.choices[0].message.content.strip()
    except Exception as e:
        logger.error(f"Groq API Error: {e}")
        if json_mode:
            return json.dumps({
                "persona": "Technical Expert",
                "sentiment": "Neutral",
                "urgency_level": "medium",
                "reasoning": "Fallback due to API error."
            })
        return f"Error: Could not retrieve response from Groq API. Details: {e}"

def _generate_openrouter(prompt: str, system_prompt: str = None, json_mode: bool = False) -> str:
    if not OPENROUTER_API_KEY:
        raise ValueError("OPENROUTER_API_KEY is not set in the environment variables.")
    
    from openai import OpenAI
    client = OpenAI(
        base_url="https://openrouter.ai/api/v1",
        api_key=OPENROUTER_API_KEY
    )
    
    messages = []
    if system_prompt:
        messages.append({"role": "system", "content": system_prompt})
    messages.append({"role": "user", "content": prompt})
    
    model_name = "meta-llama/llama-3.2-3b-instruct:free"
    
    kwargs = {}
    if json_mode:
        kwargs["response_format"] = {"type": "json_object"}
        
    try:
        response = client.chat.completions.create(
            model=model_name,
            messages=messages,
            temperature=0.2,
            **kwargs
        )
        return response.choices[0].message.content.strip()
    except Exception as e:
        logger.error(f"OpenRouter API Error: {e}")
        if json_mode:
            return json.dumps({
                "persona": "Technical Expert",
                "sentiment": "Neutral",
                "urgency_level": "medium",
                "reasoning": "Fallback due to API error."
            })
        return f"Error: Could not retrieve response from OpenRouter API. Details: {e}"

