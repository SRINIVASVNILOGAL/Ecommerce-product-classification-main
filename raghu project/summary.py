import pdfplumber
import pandas as pd
import requests
import time
import google.generativeai as genai
from langchain.prompts import ChatPromptTemplate

# --- API Keys ---
SERPER_API_KEY = "3ad72c1fb2c3cfdd21dee476af932d3fe52af171"
GEMINI_API_KEY = "AIzaSyA4LjnyX9IuLr2U4iz4xIvc6kcIFXuLBP4"

# --- Configure Gemini 1.5 Pro ---
genai.configure(api_key=GEMINI_API_KEY)
gemini = genai.GenerativeModel(model_name="models/gemini-1.5-pro-latest")

# --- Prompt Template ---
template = ChatPromptTemplate.from_template("""
You are a research assistant. Given this search output, extract:
- Website URL
- Contact Email
- Phone Number
- Any Social Media Links
Then write a 2-line summary guessing what the company does.

Company: {company}
Search Results:
{search_data}

Return ONLY in this CSV format:
Company, Website, Email, Phone, Social Media, AI Summary
""")

# --- Extract Company Names from PDF ---
def extract_company_names(pdf_path):
    companies = set()
    with pdfplumber.open(pdf_path) as pdf:
        for page in pdf.pages:
            text = page.extract_text()
            if text:
                for line in text.split("\n"):
                    line = line.strip()
                    if 2 < len(line) < 50 and any(char.isalpha() for char in line):
                        companies.add(line)
    return list(companies)

# --- Search Tool using Serper.dev ---
def search_company_details(company: str) -> str:
    url = "https://google.serper.dev/search"
    headers = {"X-API-KEY": SERPER_API_KEY, "Content-Type": "application/json"}
    body = {"q": f"{company} India contact website email phone social media"}
    r = requests.post(url, headers=headers, json=body)
    results = r.json()
    items = results.get("organic", [])
    output = ""
    for item in items[:5]:
        output += f"\nTitle: {item.get('title')}\nLink: {item.get('link')}\nSnippet: {item.get('snippet')}\n"
    return output.strip()

# --- Main Lead Generation Loop ---
def run_lead_agent(pdf_file="file.pdf", output_csv="final_leads.csv", limit=20):
    companies = extract_company_names(pdf_file)
    print(f"✅ Found {len(companies)} companies.")
    results = []

    for company in companies[:limit]:
        print(f"🔍 Processing: {company}")
        try:
            search_data = search_company_details(company)
            prompt_text = template.format(company=company, search_data=search_data)
            response = gemini.generate_content(prompt_text)
            output = response.text.split("\n")[-1].strip()
            parts = output.split(",", 5)
            if len(parts) == 6:
                results.append({
                    "Company": parts[0],
                    "Website": parts[1],
                    "Email": parts[2],
                    "Phone": parts[3],
                    "Social Media": parts[4],
                    "AI Summary": parts[5]
                })
        except Exception as e:
            print(f"⚠️ Skipped {company}: {e}")
        time.sleep(1)

    if results:
        df = pd.DataFrame(results)
        df.to_csv(output_csv, index=False)
        print(f"\n📁 Leads saved to: {output_csv}")
    else:
        print("❌ No results to save.")

# --- Run ---
if __name__ == "__main__":
    run_lead_agent("file.pdf", "final_leads.csv", limit=20)
