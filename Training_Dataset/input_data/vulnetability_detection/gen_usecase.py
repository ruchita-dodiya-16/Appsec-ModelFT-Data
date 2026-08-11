import os
import json
import anthropic
from dotenv import load_dotenv
import csv
from prompt import use_case_prompt
from concurrent.futures import ThreadPoolExecutor, as_completed

load_dotenv()

# Get API key from environment
api_key = os.getenv("ANTHROPIC_API_KEY")
if not api_key:
    raise ValueError("ANTHROPIC_API_KEY environment variable is not set. Please set it using: export ANTHROPIC_API_KEY=your_key")

client = anthropic.Anthropic(api_key=api_key)


def generate_use_cases_for_cwe(
    cwe_id: str,
    category: str,
    description: str,
    num_usecases: int
):
    prompt = use_case_prompt.format(
        cwe_id=cwe_id,
        category=category,
        description=description,
        num_usecases=num_usecases
    )   
    
    response = client.messages.create(
        model="claude-3-5-haiku-20241022",  # Updated to valid model name
        max_tokens=8000,
        messages=[  
            {"role": "user", "content": prompt}
        ],
    )

    content = response.content[0].text.strip()
    # Parse content as JSON
    try:
        json_obj = json.loads(content)
        use_cases_list = json_obj.get("use_cases", [])
    except Exception as e:
        print(f"Error decoding response for CWE {cwe_id}: {e}")
        use_cases_list = []

    return (cwe_id, category, description, use_cases_list)

input_csv = "/Users/ruchita/Downloads/Model_FT/Training_Dataset/input_data/by_classification/vulnerability_detection.csv"
output_csv = "/Users/ruchita/Downloads/Model_FT/Training_Dataset/input_data/vulnetability_detection/vulnerability_detection_usecases.csv"
num_usecases = 8

rows = []
with open(input_csv, 'r') as f_in:
    reader = csv.DictReader(f_in)
    for row in reader:
        rows.append({
            'cwe_id': row['cwe_id'],
            'category': row['name'],
            'description': row['description']
        })

fieldnames = ['cwe_id', 'category', 'description', 'use_cases']

results = []
with ThreadPoolExecutor(max_workers=4) as executor:
    future_to_row = {
        executor.submit(
            generate_use_cases_for_cwe,
            row['cwe_id'],
            row['category'],
            row['description'],
            num_usecases
        ): row for row in rows
    }
    for future in as_completed(future_to_row):
        try:
            cwe_id, category, description, use_cases_list = future.result()
            results.append({
                'cwe_id': cwe_id,
                'category': category,
                'description': description,
                'use_cases': repr(use_cases_list)
            })
        except Exception as exc:
            row = future_to_row[future]
            print(f"Error processing CWE {row['cwe_id']}: {exc}")

with open(output_csv, 'w', newline='') as f_out:
    writer = csv.DictWriter(f_out, fieldnames=fieldnames)
    writer.writeheader()
    for result in results:
        writer.writerow(result)