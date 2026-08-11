import os
import json
import anthropic
from dotenv import load_dotenv
import csv
import ast
import random
from prompt import task_prompt
from collections import Counter
from concurrent.futures import ThreadPoolExecutor, as_completed

load_dotenv()
api_key = os.getenv("ANTHROPIC_API_KEY")
if not api_key:
    raise ValueError("ANTHROPIC_API_KEY environment variable is not set. Please set it using: export ANTHROPIC_API_KEY=your_key")
client = anthropic.Anthropic(api_key=api_key)

LANGUAGE_DISTRIBUTION = {
    "c": 0.20,
    "cpp": 0.15,
    "java": 0.15,
    "python": 0.15,
    "javascript": 0.15,
    "typescript": 0.10,
    "go": 0.07,
    "php": 0.03
}
DIFFICULTIES = ["easy", "medium", "hard"]
VULNERABILITY_RATIO = 0.80

DOMAIN_KEYWORDS = {
    "finance": ["bank", "payment", "transaction", "financial", "credit", "debit", "account", "money", "currency", "trading", "investment", "loan", "mortgage", "wallet", "billing", "invoice"],
    "healthcare": ["patient", "medical", "health", "hospital", "clinic", "diagnosis", "prescription", "doctor", "nurse", "treatment", "record", "healthcare", "pharmacy", "appointment"],
    "web": ["web", "website", "browser", "http", "https", "url", "api", "rest", "endpoint", "server", "client", "request", "response"],
    "infrastructure": ["server", "network", "system", "infrastructure", "deployment", "cloud", "container", "kubernetes", "docker", "orchestration"],
    "ecommerce": ["shopping", "cart", "product", "order", "checkout", "purchase", "catalog", "inventory", "merchant", "vendor"],
    "social": ["user", "profile", "friend", "message", "post", "comment", "share", "social", "feed", "timeline"],
    "enterprise": ["enterprise", "organization", "company", "employee", "department", "workflow", "business", "corporate"],
    "iot": ["device", "sensor", "iot", "embedded", "hardware", "controller", "automation", "smart"],
    "education": ["student", "course", "learning", "education", "school", "university", "grade", "assignment"],
    "government": ["government", "public", "citizen", "service", "agency", "official", "document", "license"]
}

def extract_domain_from_usecase(use_case):
    use_case_lower = use_case.lower()
    domain_scores = {
        domain: sum(1 for keyword in keywords if keyword in use_case_lower)
        for domain, keywords in DOMAIN_KEYWORDS.items()
    }
    domain_scores = {k: v for k, v in domain_scores.items() if v > 0}
    return max(domain_scores, key=domain_scores.get) if domain_scores else "general"

def select_language():
    return random.choices(
        list(LANGUAGE_DISTRIBUTION.keys()),
        weights=list(LANGUAGE_DISTRIBUTION.values())
    )[0]

def select_difficulty():
    return random.choice(DIFFICULTIES)

def select_has_vulnerability():
    return random.random() < VULNERABILITY_RATIO

def generate_task_for_usecase(
    use_case, cwe_id, category, description, language, difficulty, has_vulnerability, max_attempts=5
):
    """
    Generates one Statement Localization sample in the OpenAI/Anthropic completions API using the statement_localization schema.
    Handles JSONL-format response parsing and field normalization.
    """
    domain = extract_domain_from_usecase(use_case)
    prompt = task_prompt.format(
        use_case=use_case,
        domain=domain,
        cwe_id=cwe_id,
        category=category,
        cwe_description=description,
        language=language,
        difficulty=difficulty,
        has_vulnerability=str(has_vulnerability).lower()
    )

    last_error_msg = None
    for attempt in range(max_attempts):
        try:
            response = client.messages.create(
                model="claude-3-5-haiku-20241022",
                max_tokens=8000,
                messages=[{"role": "user", "content": prompt}],
            )
            # Anthropic response.content is a list of MessageContentPartBase objects
            content = response.content[0].text.strip()
            # Remove markdown code fencing (```json or ```)
            if content.startswith("```json"):
                content = content[7:]
            if content.startswith("```"):
                content = content[3:]
            if content.endswith("```"):
                content = content[:-3]
            content = content.strip()
            print(content)
            print("_________________________________________")
            try:
                # The LLM's response should match the structure of code block (691-772) in @file_context_0
                # Attempt to parse. If invalid, retry up to max_attempts
                task_data = json.loads(content)
                assert set(task_data.keys()) == {"metadata", "problem_statement", "input", "output"}, f'Keys: {task_data.keys()}'
                assert "code" in task_data["input"], "'code' field missing in input"
                meta = task_data["metadata"]
                # Normalize nested fields as in example block (691-772)
                # cwe must be always a list (`["CWE-xxxx"]`)
                if "cwe" in meta and isinstance(meta["cwe"], str):
                    meta["cwe"] = [meta["cwe"]]
                if not meta.get("cwe"):
                    meta["cwe"] = [cwe_id]
                if not meta.get("domain"):
                    meta["domain"] = domain
                if not meta.get("subcategory"):
                    meta["subcategory"] = category
                if not meta.get("difficulty"):
                    meta["difficulty"] = difficulty
                if not meta.get("severity"):
                    meta["severity"] = "medium"
                meta["language"] = language
                # Output normalization according to robust schema in example
                out = task_data["output"]
                proper_bool = bool(out.get("is_vulnerable", False))
                out["is_vulnerable"] = proper_bool
                # See @file_context_0: If not vulnerable, locations==[] and reviewed_hotspots required;
                # If vulnerable, reviewed_hotspots==[] and locations required and non-empty
                if proper_bool:
                    if not out.get("locations") or not isinstance(out["locations"], list) or not out["locations"]:
                        raise AssertionError("Vulnerable, but 'locations' not present or empty")
                    out["reviewed_hotspots"] = []
                else:
                    out["locations"] = []
                    if not out.get("reviewed_hotspots") or not isinstance(out["reviewed_hotspots"], list) or not out["reviewed_hotspots"]:
                        raise AssertionError("Not vulnerable, but 'reviewed_hotspots' not present or empty")
                # Add missing values if absent, using response schema
                if "confidence" not in out or not isinstance(out["confidence"], (int, float)):
                    out["confidence"] = 1.0
                if "reasoning" not in out:
                    out["reasoning"] = {"summary": "", "steps": []}
                # Success: structure matches @file_context_0 (691-772)
                return task_data
            except (json.JSONDecodeError, AssertionError, KeyError) as e:
                last_error_msg = (
                    f"Error parsing/validating response for use case '{use_case[:50]}...': {e}"
                )
                print(last_error_msg)
                error_snippet = content[:500] if len(content) > 500 else content
                print(f"Response content: {error_snippet}")
                print(f"\n--- JSON PARSE ERROR (attempt {attempt+1}/{max_attempts}) ---\n")
                if attempt < max_attempts - 1:
                    print("Retrying LLM call for same input...\n")
                continue
        except Exception as e:
            last_error_msg = f"Error generating task for use case '{use_case[:50]}...': {e}"
            print(last_error_msg)
            break
    print(f"Failed all attempts for use case '{use_case[:50]}...'.")
    if last_error_msg:
        print(last_error_msg)
    return None

def generate_tasks_for_row(row, tasks_per_usecase=10):
    cwe_id = row['cwe_id']
    category = row['category']
    description = row['description']
    try:
        use_cases_list = ast.literal_eval(row['use_cases'])
    except (ValueError, SyntaxError) as e:
        print(f"Error parsing use_cases for CWE {cwe_id}: {e}")
        return []

    if not isinstance(use_cases_list, list):
        print(f"use_cases is not a list for CWE {cwe_id}")
        return []

    tasks = []
    for use_case in use_cases_list:
        for _ in range(tasks_per_usecase):
            language = select_language()
            difficulty = select_difficulty()
            has_vulnerability = select_has_vulnerability()
            task = generate_task_for_usecase(
                use_case, cwe_id, category, description, language,
                difficulty, has_vulnerability
            )
            if task:
                tasks.append(task)
    return tasks

def main():
    # Inputs/outputs according to prompt.py schema; see @file_context_0, expect rows to yield responses like block (691-772)
    input_csv = "/Users/ruchita/Downloads/Model_FT/Training_Dataset/input_data/statement_localization/statement_localization_usecases.csv"
    output_jsonl = "/Users/ruchita/Downloads/Model_FT/Training_Dataset/input_data/statement_localization/statement_localization_tasks.jsonl"
    tasks_per_usecase = 1

    rows = []
    with open(input_csv, 'r') as f_in:
        reader = csv.DictReader(f_in)
        for row in reader:
            rows.append(row)

    print(f"Processing {len(rows)} rows...")

    all_tasks = []
    language_counter = Counter()
    difficulty_counter = Counter()
    vulnerability_counter = Counter()

    with ThreadPoolExecutor(max_workers=5) as executor:
        future_to_row = {
            executor.submit(generate_tasks_for_row, row, tasks_per_usecase): row
            for row in rows
        }
        for future in as_completed(future_to_row):
            try:
                tasks = future.result()
                all_tasks.extend(tasks)
                for task in tasks:
                    meta = task.get("metadata", {})
                    language_counter[meta.get("language", "unknown")] += 1
                    difficulty_counter[meta.get("difficulty", "unknown")] += 1
                    vuln = task.get("output", {}).get("is_vulnerable", False)
                    vulnerability_counter[vuln] += 1
                row = future_to_row[future]
                print(f"Generated {len(tasks)} tasks for CWE {row['cwe_id']}")
            except Exception as exc:
                row = future_to_row[future]
                print(f"Error processing CWE {row['cwe_id']}: {exc}")

    if all_tasks:
        with open(output_jsonl, 'w', encoding='utf-8') as f_out:
            for task in all_tasks:
                json.dump(task, f_out, ensure_ascii=False)
                f_out.write('\n')

        print(f"\nGenerated {len(all_tasks)} tasks total")
        total = sum(language_counter.values())
        print(f"\nLanguage distribution:")
        for lang, count in sorted(language_counter.items()):
            pct = (count / total * 100) if total > 0 else 0
            print(f"  {lang}: {count} ({pct:.1f}%)")
        print(f"\nDifficulty distribution:")
        for diff, count in sorted(difficulty_counter.items()):
            pct = (count / total * 100) if total > 0 else 0
            print(f"  {diff}: {count} ({pct:.1f}%)")
        print(f"\nVulnerability distribution:")
        for has_vuln, count in sorted(vulnerability_counter.items()):
            pct = (count / total * 100) if total > 0 else 0
            print(f"  {has_vuln}: {count} ({pct:.1f}%)")
        print(f"\nOutput saved to: {output_jsonl}")
    else:
        print("No tasks generated!")

if __name__ == "__main__":
    main()