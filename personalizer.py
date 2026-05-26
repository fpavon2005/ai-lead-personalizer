import json
import os
import logging

logger = logging.getLogger("LeadPersonalizer")

GEMINI_API_KEY = os.getenv("GEMINI_API_KEY", "")

def compile_personalized_pitch(nombre: str, empresa: str, tecnologias: str) -> str:
    """Invokes Google Gemini LLM to compile an ultra-targeted, non-generic pitch.
    
    Falls back to dynamic rules-based NLP generation if keys are unconfigured.
    """
    prompt = f"""
    Write a short, highly-targeted, 2-sentence freelance proposal/intro pitch to the following lead.
    Keep it conversational, professional, and explain how our Python backend and automation experience can help them.
    Do NOT use generic corporate fluff. Match the candidate skills with their stack.
    
    LEAD DETAILS:
    - Name: {nombre}
    - Company: {empresa}
    - Tech Stack: {tecnologias}
    """
    
    if GEMINI_API_KEY.strip():
        try:
            logger.info(f"Connecting to Gemini API to generate pitch for: '{nombre}' ({empresa})...")
            import google.generativeai as genai
            genai.configure(api_key=GEMINI_API_KEY.strip())
            model = genai.GenerativeModel("gemini-1.5-flash")
            
            response = model.generate_content(prompt)
            pitch = response.text.strip()
            
            # Clean quotes or linebreaks if any
            pitch = pitch.replace('"', '').strip()
            logger.info("Successfully generated pitch from Gemini model.")
            return pitch
        except Exception as e:
            logger.warning(f"Failed to fetch AI pitch from Gemini API: {str(e)}. Using fallback...")
    else:
        logger.info(f"No GEMINI_API_KEY loaded. Triggering local mock pitch compiler for '{nombre}'...")

    # Smart personalized backup copywriting builder
    if "scrap" in tecnologias.lower():
        pitch = f"Hi {nombre}, I noticed {empresa} is scaling up AI data curation tasks. I specialize in building stealthy Python scraping pipelines with Playwright that extract web details safely at scale—I'd love to help streamline your data inputs!"
    elif "api" in tecnologias.lower() or "backend" in tecnologias.lower():
        pitch = f"Hi {nombre}, your backend operations at {empresa} look very exciting. I specialize in developing modular FastAPI backend architectures and asynchronous background task workers that can help scale your APIs immediately."
    else:
        pitch = f"Hi {nombre}, I saw that {empresa} utilizes {tecnologias}. I specialize in writing custom Python automation scripts and Google API integrations to cut manual spreadsheet tasks in half—I'd love to help automate your bottlenecks!"
        
    return pitch
