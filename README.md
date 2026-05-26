# 🤖 AI Lead Personalizer & Google Sheets Automator

An automated business operations and sales agent built in Python. This app integrates with the Google Sheets API to read targeted business prospect leads, uses the Google Gemini 1.5 API to research company parameters and write highly-personalized sales intro pitches, and updates live spreadsheet databases.

---

## 🛠️ Tech Stack & Key Features

*   **Google Sheets Integration**: Connects via official `googleapiclient.discovery` utilizing OAuth 2.0 (`credentials.json` and `token.json` tokens).
*   **Dual Storage Database Driver**: Detects missing Google API credentials and automatically drops back to local **Pandas/Openpyxl Excel sheets (`leads_database.xlsx`)** to run tests instantly offline.
*   **Gemini Cognitive Outreach**: Custom target segment prompt engineering compiles professional, natural, and persuasive 2-sentence freelance email intros.
*   **Smart local copywriting simulation**: Runs detailed custom mock copywriters based on company skills if API keys are not supplied.

---

## 📐 Architecture Workflow

```mermaid
graph TD
    Sheet["Google Sheets API / Local leads_database.xlsx"] -->|1. Fetch leads list| Main["Pipeline Coordinator"]
    Main -->|2. Check pending item status| Personalizer["AI Personalizer Prompt Compiler"]
    Personalizer -->|3. Query context details| LLM["Google Gemini API"]
    LLM -->|4. Generate specialized pitch| Personalizer
    Personalizer -->|5. Update state & pitch| Sheet
```

---

## 🚀 How to Install and Run

### 1. Configure the Environment
Open a terminal in this directory and create a virtual environment:
```bash
python3 -m venv venv
source venv/bin/activate
pip install -r requirements.txt
```

### 2. Set Up Credentials (Optional)
To use real Google Sheets APIs, place your Google Cloud OAuth Client credentials file renamed as `credentials.json` in this directory.

To use real AI copywriting, create a `.env` file in the root folder:
```env
GEMINI_API_KEY=your_gemini_api_key_here
SPREADSHEET_ID=your_google_sheet_id_here
```
*(If no Google APIs or Gemini keys are set, the application automatically builds a beautiful spreadsheet named `leads_database.xlsx` and runs local mock copywriter pipelines, working immediately out of the box).*

### 3. Run the Automator
```bash
python main.py
```

---

## 📋 Required Google Sheet Headers

If using a live Google Sheet, ensure your target sheet contains exactly these column header names in Row 1:
`Email` | `Empresa` | `Nombre` | `Tecnología` | `Pitch Personalizado` | `Estado`

---

## 👤 Developer Profile
Created as part of a Python Automation portfolio for independent remote contracts.
👉 *LinkedIn: [Facundo Pavon](https://linkedin.com)*
👉 *GitHub: [@fpavon2005](https://github.com/fpavon2005)*
