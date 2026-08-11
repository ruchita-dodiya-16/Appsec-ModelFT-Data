import os
import json
import anthropic
from dotenv import load_dotenv
import csv
from prompt import use_case_prompt
load_dotenv()

# Get API key from environment
api_key = os.getenv("ANTHROPIC_API_KEY")
if not api_key:
    raise ValueError("ANTHROPIC_API_KEY environment variable is not set. Please set it using: export ANTHROPIC_API_KEY=your_key")

client = anthropic.Anthropic(api_key=api_key)


def generate_business_intent_for_cwe(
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
        max_tokens=16000,
        messages=[  
            {"role": "user", "content": prompt}
        ],
    )

    business_intent = response.content[0].text.strip()

    return business_intent


input_csv = "/Users/ruchita/Downloads/Model_FT/Training_Dataset/input_data/by_classification/business_logic___policy.csv"
num_usecases = 10
with open(input_csv, 'r') as f:
    reader = csv.DictReader(f)
    for row in reader:
        cwe_id = row['cwe_id']
        category = row['name']
        description = row['description']
        business_intent = generate_business_intent_for_cwe(cwe_id, category, description, num_usecases)
        print(cwe_id, "\n", category, "\n", description)
        print(business_intent)
        break