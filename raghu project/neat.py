import pdfplumber
import pandas as pd
import re
from fuzzywuzzy import fuzz
from collections import defaultdict

def extract_booth_and_company_from_layout(pdf_path):
    booth_pattern = re.compile(r'\b[A-Z]{1,2}-\d{1,3}[A-Z]?\b')
    results = []

    with pdfplumber.open(pdf_path) as pdf:
        for page in pdf.pages:
            words = page.extract_words()
            booths = []
            others = []

            for word in words:
                if booth_pattern.fullmatch(word['text']):
                    booths.append(word)
                else:
                    others.append(word)

            for booth in booths:
                booth_text = booth['text']
                bx0, by0, bx1, by1 = booth['x0'], booth['top'], booth['x1'], booth['bottom']
                booth_center_x = (bx0 + bx1) / 2
                booth_center_y = (by0 + by1) / 2

                # Find nearby words within a radius
                nearby_words = []
                for word in others:
                    wx0, wy0, wx1, wy1 = word['x0'], word['top'], word['x1'], word['bottom']
                    word_center_x = (wx0 + wx1) / 2
                    word_center_y = (wy0 + wy1) / 2

                    dx = booth_center_x - word_center_x
                    dy = booth_center_y - word_center_y
                    dist = (dx**2 + dy**2)**0.5

                    if abs(dy) < 70 and abs(dx) < 180 and dy < 90:
                        nearby_words.append((dist, word['text']))

                # Sort and merge nearby words into a single name
                nearby_words = sorted(nearby_words, key=lambda x: x[0])
                company_name = " ".join([w[1] for w in nearby_words[:3]]) if nearby_words else "Not Found"
                results.append((booth_text, company_name))

    df = pd.DataFrame(results, columns=["Booth No", "Company Name"])
    return df


def clean_company_name(name):
    name = name.strip()

    # Remove if only digits or very short junk
    if re.fullmatch(r'\d{1,3}', name):
        return None
    if len(name) < 3 or sum(c.isalpha() for c in name) < 3:
        return None

    # Clean known codes
    short_valids = {'VP', 'AK', 'SK', 'HB', 'CS', 'RT'}
    if name.upper() in short_valids:
        return name.upper()

    return name


def clean_booth_company_dataframe(df):
    # Basic clean
    df['Company Name'] = df['Company Name'].apply(clean_company_name)
    df = df.dropna(subset=['Company Name'])

    # Fuzzy deduplication
    cleaned_names = []
    final_rows = []
    for _, row in df.iterrows():
        booth, name = row['Booth No'], row['Company Name']
        found_similar = False
        for cname in cleaned_names:
            if fuzz.partial_ratio(name.lower(), cname.lower()) > 90:
                found_similar = True
                break
        if not found_similar:
            cleaned_names.append(name)
            final_rows.append((booth, name))

    cleaned_df = pd.DataFrame(final_rows, columns=["Booth No", "Company Name"])
    cleaned_df = cleaned_df.drop_duplicates(subset='Booth No').reset_index(drop=True)
    return cleaned_df


if __name__ == "__main__":
    pdf_path = "file.pdf"  # Replace with your actual PDF path
    raw_df = extract_booth_and_company_from_layout(pdf_path)
    cleaned_df = clean_booth_company_dataframe(raw_df)

    cleaned_df.to_csv("final_booth_company_cleaned.csv", index=False)
    print("✅ Final cleaned CSV saved to: final_booth_company_cleaned.csv")
