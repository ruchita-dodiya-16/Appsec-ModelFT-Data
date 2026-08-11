import os
import json
import anthropic
from dotenv import load_dotenv
import csv
import random
from concurrent.futures import ThreadPoolExecutor, as_completed

# Prompt for generating one complex, unique application use case per CWE category
COMPLEX_USECASE_PROMPT = """
CWE ID: {cwe_id}
Category: {category}
Description: {description}

You are an expert application architect and security specialist. For the above CWE category, design ONE complex, realistic, and unique application use case (not a trivial or generic example), where this vulnerability could arise in practice. 

Requirements for the use case:
- The context/application should be different from typical textbook or canonical examples.
- The scenario should be technically detailed, describing the nature of the application/system, relevant architecture, and how the security flaw could be introduced in the development or deployment process.
- The use case should illustrate advanced, real-world conditions under which this vulnerability appears, e.g. with consideration for integration with third-party components, API design, user access patterns, data flows, or deployment specifics.
- Write clearly and thoroughly, so that a developer or tester will understand exactly how the vulnerability manifests in this situation.

Reply ONLY with a valid JSON object in the format below. Make sure your response is directly parsable by a standard JSON parser without any extra characters or code formatting. If you cannot comply or you make a formatting error, regenerate your answer until it is a valid, parsable JSON object.

JSON format:
{{
    "cwe_id": "{cwe_id}",
    "category": "{category}",
    "description": "{description}",
    "complex_application_usecase": {{
        "title": "<short descriptive title>",
        "context": "<what is the application/system, and its technical background>"
    }}
}}
"""

input_csv = "/Users/ruchita/Downloads/Model_FT/Training_Dataset/input_data/cwe_training_final.csv"
output_csv = "/Users/ruchita/Downloads/Model_FT/Benchmarking-dataset/complex_usecases.csv"

# Read all CWE rows
rows = []
with open(input_csv, "r", encoding="utf-8") as f_in:
    reader = csv.DictReader(f_in)
    for row in reader:
        rows.append({
            "cwe_id": row["cwe_id"],
            "category": row["name"],
            "description": row["description"]
        })

# Select only one random CWE for generation, as in the provided example
selected_cwes = random.sample(rows, min(100, len(rows)))

load_dotenv()
api_key = os.getenv("ANTHROPIC_API_KEY")
if not api_key:
    raise ValueError("ANTHROPIC_API_KEY environment variable is not set. Please set it using: export ANTHROPIC_API_KEY=your_key")

client = anthropic.Anthropic(api_key=api_key)

def generate_complex_use_case_for_cwe(cwe_id, category, description, max_retries=3):
    prompt = COMPLEX_USECASE_PROMPT.format(
        cwe_id=cwe_id, category=category, description=description
    ).strip()
    last_exception = None
    for attempt in range(max_retries):
        response = client.messages.create(
            model="claude-3-5-haiku-20241022",
            max_tokens=4000,
            messages=[{"role": "user", "content": prompt}],
        )
        content = response.content[0].text.strip()
        try:
            # Robust JSON decode: Remove/control for unexpected characters
            # Fix for possible control characters/trailing whitespace
            content_clean = content.replace('\x00', '').strip()
            # Remove invalid control character(s) from JSON, e.g. line breaks or some 0x1f etc
            content_clean = ''.join(ch for ch in content_clean if ch >= ' ' or ch in '\n\r\t')
            # Sometimes the model returns extra characters before/after the JSON, so try to extract
            first_brace = content_clean.find('{')
            last_brace = content_clean.rfind('}')
            if first_brace > -1 and last_brace > -1:
                content_clean = content_clean[first_brace:last_brace+1]
            json_obj = json.loads(content_clean)
            complex_usecase = json_obj.get("complex_application_usecase", {})
            return {
                "cwe_id": cwe_id,
                "category": category,
                "description": description,
                "complex_application_usecase": json.dumps(complex_usecase, ensure_ascii=False)
            }
        except Exception as e:
            last_exception = e
            print(f"Error decoding response for CWE {cwe_id} (attempt {attempt+1}): {e}\nRaw output:\n{content}\nRegenerating response...\n")
    # After retries fail, return empty case
    print(f"Failed to get valid JSON response for CWE {cwe_id} after {max_retries} attempts.")
    return {
        "cwe_id": cwe_id,
        "category": category,
        "description": description,
        "complex_application_usecase": json.dumps({}, ensure_ascii=False)
    }

fieldnames = ["cwe_id", "category", "description", "complex_application_usecase"]

results = []
with ThreadPoolExecutor(max_workers=4) as executor:
    future_to_row = {
        executor.submit(
            generate_complex_use_case_for_cwe,
            row["cwe_id"],
            row["category"],
            row["description"]
        ): row for row in selected_cwes
    }
    for future in as_completed(future_to_row):
        row = future_to_row[future]
        try:
            result = future.result()
            # print(result)
            # print("_________________________________________")
            results.append(result)
            print(f"Generated use case for CWE {row['cwe_id']}")
        except Exception as exc:
            print(f"Error processing CWE {row['cwe_id']}: {exc}")

with open(output_csv, "w", newline='', encoding="utf-8") as f_out:
    writer = csv.DictWriter(f_out, fieldnames=fieldnames)
    writer.writeheader()
    for result in results:
        writer.writerow(result)