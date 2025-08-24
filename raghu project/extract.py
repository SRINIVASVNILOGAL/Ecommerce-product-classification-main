import pdfplumber
import re
import csv

def is_booth(text):
    return re.fullmatch(r"[A-Z]-\d+[A-Z]?", text)

def extract_booth_company_wide(pdf_path, output_csv="booth_company_final.csv"):
    results = []
    seen = set()

    with pdfplumber.open(pdf_path) as pdf:
        for page in pdf.pages:
            words = page.extract_words(extra_attrs=["x0", "top"])
            texts = [w['text'] for w in words]

            for i, word in enumerate(texts):
                if is_booth(word) and word not in seen:
                    booth = word
                    # Look ahead 1–20 words to find next few valid words
                    company_words = []
                    for j in range(i + 1, min(i + 20, len(texts))):
                        next_word = texts[j]
                        if is_booth(next_word):
                            break  # stop if another booth is encountered
                        if len(next_word) > 1:
                            company_words.append(next_word)
                        if len(company_words) >= 4:
                            break
                    company = " ".join(company_words).strip()
                    if company:
                        results.append((booth, company))
                        seen.add(booth)

    # Save to CSV
    with open(output_csv, "w", newline='', encoding='utf-8') as f:
        writer = csv.writer(f)
        writer.writerow(["Booth No", "Company Name"])
        writer.writerows(results)

    print(f"✅ Extracted {len(results)} booth-company entries to '{output_csv}'")

# Run it
extract_booth_company_wide("file.pdf")
