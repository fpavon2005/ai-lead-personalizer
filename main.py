import os
import logging
from dotenv import load_dotenv

# Set logging
logging.basicConfig(
    level=logging.INFO,
    format="%(asctime)s [%(levelname)s] %(message)s",
    datefmt="%Y-%m-%d %H:%M:%S"
)
logger = logging.getLogger("LeadPersonalizer")

# Load variables
load_dotenv()

from sheets_helper import GoogleSheetsDriver
from personalizer import compile_personalized_pitch

# Standard Google Sheet Configs (Placeholder details)
SPREADSHEET_ID = os.getenv("SPREADSHEET_ID", "1PlaceholderSpreadsheetID")
RANGE_NAME = "Sheet1!A:F"

def execute_enrichment_loop():
    """Main loop: Fetches pending leads, runs AI personalized pitches, and saves updates."""
    logger.info("=========================================")
    logger.info("🚀 STARTING PORTFOLIO LEAD PERSONALIZER")
    logger.info("=========================================")
    
    # 1. Fetch leads from database
    leads = GoogleSheetsDriver.get_leads_list(SPREADSHEET_ID, RANGE_NAME)
    
    if not leads:
        logger.warning("No leads found in database. Exiting...")
        return
        
    pending_leads = [l for l in leads if l.get("Estado") != "Completado"]
    logger.info(f"Loaded {len(leads)} leads. Found {len(pending_leads)} pending items to enrich.")
    
    if not pending_leads:
        logger.info("🎉 All leads are already processed! No work to do.")
        return
        
    # 2. Enrich and save each lead
    for idx, lead in enumerate(pending_leads, start=1):
        email = lead.get("Email", "")
        nombre = lead.get("Nombre", "Prospect")
        empresa = lead.get("Empresa", "Target Company")
        tecnologias = lead.get("Tecnología", "Python")
        
        logger.info(f"\nProcessing Lead [{idx}/{len(pending_leads)}]: {email}")
        
        # Compile pitch utilizing AI Personalizer
        pitch = compile_personalized_pitch(
            nombre=nombre,
            empresa=empresa,
            tecnologias=tecnologias
        )
        
        logger.info(f"Generated Pitch:\n--> '{pitch}'")
        
        # Save back to Sheet/Excel
        GoogleSheetsDriver.update_lead_pitch(
            spreadsheet_id=SPREADSHEET_ID,
            range_name=RANGE_NAME,
            email=email,
            pitch=pitch
        )
        
    logger.info("\n=========================================")
    logger.info("🎉 PORTFOLIO LEAD PERSONALIZER PIPELINE FINISHED")
    logger.info("=========================================")

if __name__ == "__main__":
    execute_enrichment_loop()
