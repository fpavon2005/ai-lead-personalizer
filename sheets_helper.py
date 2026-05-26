import os
import logging
import pandas as pd

logger = logging.getLogger("LeadPersonalizer")

LOCAL_DATABASE = "leads_database.xlsx"

def initialize_local_database():
    """Generates a highly-stylized mock Excel sheet if Google credentials are not set up."""
    if not os.path.exists(LOCAL_DATABASE):
        logger.info(f"Local database not found. Creating styled template: '{LOCAL_DATABASE}'...")
        leads = [
            {"Email": "contact@pubgenius.io", "Empresa": "Pubgenius Inc.", "Nombre": "Sarah Jenkins", "Tecnología": "Python, React, Django", "Pitch Personalizado": "", "Estado": "Pendiente"},
            {"Email": "hr@mustardsystems.com", "Empresa": "Mustard Systems Ltd.", "Nombre": "David Ross", "Tecnología": "Python Backend, PostgreSQL", "Pitch Personalizado": "", "Estado": "Pendiente"},
            {"Email": "hiring@deccanexperts.ai", "Empresa": "Deccan AI Experts", "Nombre": "Aditya Sharma", "Tecnología": "AI Data Curation, Python, Scraping", "Pitch Personalizado": "", "Estado": "Pendiente"}
        ]
        df = pd.DataFrame(leads)
        df.to_excel(LOCAL_DATABASE, index=False)

class GoogleSheetsDriver:
    
    @staticmethod
    def get_leads_list(spreadsheet_id: str, range_name: str) -> list:
        """Fetches lead parameters from a live Google Sheet using official discovery clients.
        
        Falls back seamlessly to local Excel mock database if credentials are not configured.
        """
        logger.info("Attempting to connect to Google Sheets API...")
        
        credentials_exist = os.path.exists("credentials.json") or os.path.exists("token.json")
        
        if not credentials_exist:
            logger.warning("No Google API credentials found. Seamlessly switching to local Excel engine...")
            initialize_local_database()
            df = pd.read_excel(LOCAL_DATABASE)
            df = df.fillna("")
            df["Pitch Personalizado"] = df["Pitch Personalizado"].astype(str)
            df["Estado"] = df["Estado"].astype(str)
            return df.to_dict(orient="records")
            
        try:
            from google.oauth2.credentials import Credentials
            from google_auth_oauthlib.flow import InstalledAppFlow
            from google.auth.transport.requests import Request
            from googleapiclient.discovery import build
            
            SCOPES = ['https://www.googleapis.com/auth/spreadsheets']
            creds = None
            
            if os.path.exists('token.json'):
                creds = Credentials.from_authorized_user_file('token.json', SCOPES)
                
            if not creds or not creds.valid:
                if creds and creds.expired and creds.refresh_token:
                    creds.refresh(Request())
                else:
                    flow = InstalledAppFlow.from_client_secrets_file('credentials.json', SCOPES)
                    creds = flow.run_local_server(port=0)
                with open('token.json', 'w') as token:
                    token.write(creds.to_json())
                    
            service = build('sheets', 'v4', credentials=creds)
            sheet = service.spreadsheets()
            result = sheet.values().get(spreadsheetId=spreadsheet_id, range=range_name).execute()
            rows = result.get('values', [])
            
            if not rows:
                return []
                
            # Parse rows into list of dictionaries
            headers = rows[0]
            leads = []
            for r in rows[1:]:
                # Align columns
                padded_row = r + [""] * (len(headers) - len(r))
                leads.append(dict(zip(headers, padded_row)))
                
            logger.info("Successfully fetched leads directly from Google Sheets API.")
            return leads
            
        except Exception as e:
            logger.error(f"Failed to connect to Google Sheets API: {str(e)}. Falling back to local Excel...")
            initialize_local_database()
            df = pd.read_excel(LOCAL_DATABASE)
            df = df.fillna("")
            return df.to_dict(orient="records")

    @staticmethod
    def update_lead_pitch(spreadsheet_id: str, range_name: str, email: str, pitch: str):
        """Updates the customized sales pitch back to the Google Sheet or local Excel database."""
        logger.info(f"Updating pitch status for lead: {email}...")
        
        credentials_exist = os.path.exists("credentials.json") or os.path.exists("token.json")
        
        if not credentials_exist:
            # Update local Excel database
            df = pd.read_excel(LOCAL_DATABASE)
            df["Pitch Personalizado"] = df["Pitch Personalizado"].astype(str)
            df["Estado"] = df["Estado"].astype(str)
            
            df.loc[df["Email"] == email, "Pitch Personalizado"] = pitch
            df.loc[df["Email"] == email, "Estado"] = "Completado"
            df.to_excel(LOCAL_DATABASE, index=False)
            logger.info("Successfully logged update in local Excel database.")
            return
            
        try:
            # Full Google Sheets update logic
            # This searches for the email and updates the row
            from googleapiclient.discovery import build
            from google.oauth2.credentials import Credentials
            
            creds = Credentials.from_authorized_user_file('token.json')
            service = build('sheets', 'v4', credentials=creds)
            sheet = service.spreadsheets()
            
            # 1. Fetch current rows
            result = sheet.values().get(spreadsheetId=spreadsheet_id, range=range_name).execute()
            rows = result.get('values', [])
            
            # Find matching email index (1-based row index for Google Sheets)
            headers = rows[0]
            email_col = headers.index("Email")
            pitch_col = headers.index("Pitch Personalizado")
            state_col = headers.index("Estado")
            
            row_to_update = -1
            for idx, r in enumerate(rows[1:], start=2):
                if len(r) > email_col and r[email_col] == email:
                    row_to_update = idx
                    break
                    
            if row_to_update != -1:
                # Update Pitch
                pitch_range = f"Sheet1!{chr(65 + pitch_col)}{row_to_update}"
                sheet.values().update(
                    spreadsheetId=spreadsheet_id,
                    range=pitch_range,
                    valueInputOption="RAW",
                    body={"values": [[pitch]]}
                ).execute()
                
                # Update State
                state_range = f"Sheet1!{chr(65 + state_col)}{row_to_update}"
                sheet.values().update(
                    spreadsheetId=spreadsheet_id,
                    range=state_range,
                    valueInputOption="RAW",
                    body={"values": [["Completado"]]}
                ).execute()
                logger.info(f"Successfully uploaded updates to Google Sheet row {row_to_update}.")
        except Exception as e:
            logger.error(f"Failed to update Google Sheet cell: {str(e)}")
