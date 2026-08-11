import os
import json
import anthropic
from dotenv import load_dotenv
from concurrent.futures import ThreadPoolExecutor, as_completed

load_dotenv()

input_jsonl_path = "/Users/ruchita/Downloads/Model_FT/Training_Dataset/input_data/statement_localization/statement_localization_tasks.jsonl"
output_jsonl_path = "/Users/ruchita/Downloads/Model_FT/Training_Dataset/input_data/statement_localization/statement_localization_tasks_with_response.jsonl"

# Get Anthropic API key from environment
api_key = os.getenv("ANTHROPIC_API_KEY")
if not api_key:
    raise ValueError("ANTHROPIC_API_KEY environment variable is not set. Please set it using: export ANTHROPIC_API_KEY=your_key")

client = anthropic.Anthropic(api_key=api_key)

def query_llm(problem_statement, input_code):
    prompt = (
        "You are an expert and application security engineer. Carefully analyze the following problem statement and its associated code. Generate a thorough, technically detailed assistant response as an expert, identifying and explaining all relevant security implications, vulnerabilities, and risks. Provide step-by-step reasoning, cite code evidence, and describe mitigations or secure design recommendations. Your answer should explicitly demonstrate deep subject matter expertise, clear security evaluation, and professional communication standards.\n\n"
        "Problem Statement:\n"
        f"{problem_statement}\n\n"
        "Associated Code (multiple files may be included, provided as stringified JSON):\n"
        f"{input_code}\n\n"
        "Assistant Response:"
    )
    try:
        response = client.messages.create(
            model="claude-3-5-haiku-20241022",
            max_tokens=1024,
            temperature=0.2,
            messages=[
                {"role": "user", "content": prompt}
            ],
        )
        return response.content[0].text.strip()
    except Exception as e:
        return f"[LLM ERROR]: {str(e)}"

def process_entry(entry):
    problem_statement = entry.get("problem_statement")
    input_code = json.dumps(entry.get("input", {}), ensure_ascii=False)
    if not problem_statement:
        entry["assistant_response"] = "No problem_statement found."
    else:
        assistant_response = query_llm(problem_statement, input_code)
        output_data = entry.get("output", {})
        output_data["assistant_response"] = assistant_response
        entry["output"] = output_data
    return entry

with open(input_jsonl_path, "r", encoding="utf-8") as infile, \
     open(output_jsonl_path, "w", encoding="utf-8") as outfile:

    lines = infile.readlines()
    entries = [json.loads(line) for line in lines]

    # You can adjust max_workers to your needs/CPU capacity
    with ThreadPoolExecutor(max_workers=7) as executor:
        future_to_idx = {executor.submit(process_entry, entry): idx for idx, entry in enumerate(entries)}
        results = [None] * len(entries)
        for future in as_completed(future_to_idx):
            idx = future_to_idx[future]
            try:
                result_entry = future.result()
            except Exception as e:
                result_entry = {"error": f"Processing failed: {str(e)}"}
            results[idx] = result_entry

    for entry in results:
        outfile.write(json.dumps(entry, ensure_ascii=False) + "\n")