import os
import csv
import json
import anthropic
from dotenv import load_dotenv
import random
from concurrent.futures import ThreadPoolExecutor, as_completed

# === Configuration ===
LANGUAGE_DISTRIBUTION = {
    "python": 0.35,
    "javascript": 0.25,
    "typescript": 0.15,
    "java": 0.10,
    "go": 0.10,
    "php": 0.05
}

DIFFICULTIES = ["easy", "medium", "hard"]

VULN_COUNT_DISTRIBUTION = {
    0: 0.15,
    1: 0.35,
    2: 0.30,
    3: 0.20
}

load_dotenv()

api_key = os.getenv("ANTHROPIC_API_KEY")
if not api_key:
    raise ValueError("ANTHROPIC_API_KEY environment variable is not set.")

client = anthropic.Anthropic(api_key=api_key)

OUTPUT_DIR = "/Users/ruchita/Downloads/Model_FT/Benchmarking-dataset/DATASET"

# Tools for the agent
TOOLS = [
    {
        "name": "write_code_file",
        "description": "Write a code file to the application. Use this to create each source code file for the application. Choose meaningful, realistic file names based on the file's purpose.",
        "input_schema": {
            "type": "object",
            "properties": {
                "filename": {
                    "type": "string",
                    "description": "The filename with extension (e.g., 'auth_service.py', 'database_handler.js', 'UserController.java'). Choose a descriptive name that reflects the file's purpose."
                },
                "content": {
                    "type": "string",
                    "description": "The complete source code content of the file."
                },
                "description": {
                    "type": "string",
                    "description": "Brief description of what this file does in the application."
                }
            },
            "required": ["filename", "content", "description"]
        }
    },
    {
        "name": "report_vulnerabilities",
        "description": "Report all vulnerabilities present in the generated code. Call this AFTER writing all code files.",
        "input_schema": {
            "type": "object",
            "properties": {
                "vulnerabilities": {
                    "type": "array",
                    "items": {
                        "type": "object",
                        "properties": {
                            "vuln_type": {"type": "string", "description": "Type of vulnerability (e.g., SQL Injection, XSS, IDOR)"},
                            "cwe_id": {"type": "string", "description": "CWE ID number"},
                            "file_name": {"type": "string", "description": "Name of file containing the vulnerability"},
                            "line_numbers": {"type": "array", "items": {"type": "integer"}, "description": "Line numbers where vulnerability exists"},
                            "function_name": {"type": "string", "description": "Function/method containing the vulnerability"},
                            "description": {"type": "string", "description": "Brief explanation of the vulnerability"}
                        },
                        "required": ["vuln_type", "cwe_id", "file_name", "line_numbers", "function_name", "description"]
                    },
                    "description": "List of all vulnerabilities in the code. Empty array if code is secure."
                }
            },
            "required": ["vulnerabilities"]
        }
    },
    {
        "name": "complete_task",
        "description": "Signal that you have finished generating all files and reporting vulnerabilities.",
        "input_schema": {
            "type": "object",
            "properties": {
                "summary": {
                    "type": "string",
                    "description": "Brief summary of what was generated."
                }
            },
            "required": ["summary"]
        }
    }
]

# Agent system prompt
AGENT_SYSTEM_PROMPT = """You are an elite security researcher and software engineer creating benchmark challenges for vulnerability detection AI models.

Your task is to generate a COMPLEX, PRODUCTION-GRADE multi-file application that will challenge advanced AI models in finding security vulnerabilities.

You have access to tools to write code files and report vulnerabilities. You MUST:
1. Create 2-3 code files using the write_code_file tool
2. Choose UNIQUE, MEANINGFUL file names based on the application context (NOT generic names like main.py or utils.py every time)
3. After writing all files, use report_vulnerabilities to document any vulnerabilities
4. Finally, call complete_task

CRITICAL REQUIREMENTS:

1. **FILE NAMING**: 
   - Choose creative, context-appropriate file names
   - Examples: auth_middleware.py, payment_processor.js, PatientDataService.java
   - Names should reflect the actual functionality in the file
   - NEVER use the same file names across different tasks

2. **CODE COMPLEXITY**:
   - Each file: 50-150+ lines minimum
   - Complex control flow, nested logic, async patterns
   - Realistic business logic with data transformations
   - Proper imports/dependencies between files
   - Multiple classes/functions per file

3. **VULNERABILITY REQUIREMENTS**:
   - Hide vulnerabilities deep within legitimate business logic
   - Use multiple levels of indirection (data flows through 3-5+ functions)
   - Vulnerabilities can span multiple files (source in one, sink in another)
   - Add decoy patterns that look suspicious but are safe
   - For secure code: add misleading patterns that appear vulnerable but aren't

4. **MAKE IT CHALLENGING**:
   - This is for benchmarking AI models - make detection EXTREMELY difficult
   - No trivial/textbook vulnerability patterns
   - Use variable aliasing, indirect calls, complex data transformations
"""

TASK_PROMPT = """Generate a multi-file {language} application for this scenario:

=== APPLICATION ===
Title: {usecase_title}
Context: {usecase_context}

=== SECURITY PARAMETERS ===
- Primary CWE Focus: CWE-{cwe_id} ({category})
- CWE Description: {cwe_description}
- Difficulty Level: {difficulty}
- Number of Vulnerabilities to Include: {vuln_count}

=== INSTRUCTIONS ===
{vuln_instructions}

Create 2-3 files with UNIQUE, MEANINGFUL names that fit this specific application.
Write complex, realistic code that would challenge advanced AI security analysis.

Start by writing the first code file using the write_code_file tool.
"""

VULN_INSTRUCTIONS = """
- Include EXACTLY {vuln_count} distinct, well-hidden vulnerabilities
- At least one should be related to CWE-{cwe_id}
- Make vulnerabilities NON-OBVIOUS and realistic
- Spread data flow across multiple files when possible
- After writing all files, report each vulnerability with EXACT line numbers
"""

SECURE_INSTRUCTIONS = """
- Include ZERO actual vulnerabilities - code must be completely secure
- Add DECOY patterns that look suspicious but are actually safe
- Include proper input validation and secure coding practices
- After writing all files, report empty vulnerabilities array
"""

PROBLEM_STATEMENTS = [
    "Analyze the following {language} application and identify all security vulnerabilities present in the codebase. For each vulnerability found, specify the file name, line numbers, vulnerability type, and provide a brief explanation of the security risk.",
    "Review this {language} codebase for security issues. Your task is to find and document any vulnerabilities, including their exact locations (file and line numbers), the type of vulnerability (e.g., SQL Injection, XSS, IDOR), and the potential impact.",
    "Perform a comprehensive security audit of this {language} application. Identify all security flaws, specify the vulnerable code locations with file names and line numbers, classify each vulnerability by type/CWE, and explain how each could be exploited.",
    "Examine this {language} codebase and detect any security vulnerabilities. Report each finding with: (1) file name, (2) line number(s), (3) vulnerability type, (4) severity assessment, and (5) brief description of the issue.",
]


def sample_language():
    langs = list(LANGUAGE_DISTRIBUTION.keys())
    probs = list(LANGUAGE_DISTRIBUTION.values())
    return random.choices(langs, weights=probs, k=1)[0]


def sample_vuln_count():
    counts = list(VULN_COUNT_DISTRIBUTION.keys())
    probs = list(VULN_COUNT_DISTRIBUTION.values())
    return random.choices(counts, weights=probs, k=1)[0]


def run_agent(task_prompt, app_folder):
    """Run the Claude agent to generate files."""
    
    files_created = []
    vulnerabilities = []
    
    messages = [{"role": "user", "content": task_prompt}]
    
    max_iterations = 15
    iteration = 0
    
    while iteration < max_iterations:
        iteration += 1
        
        response = client.messages.create(
            model="claude-3-5-haiku-20241022",
            max_tokens=8000,
            system=AGENT_SYSTEM_PROMPT,
            tools=TOOLS,
            messages=messages
        )
        
        # Check if we need to process tool calls
        if response.stop_reason == "tool_use":
            # Process each tool use in the response
            tool_results = []
            
            for content_block in response.content:
                if content_block.type == "tool_use":
                    tool_name = content_block.name
                    tool_input = content_block.input
                    tool_id = content_block.id
                    
                    if tool_name == "write_code_file":
                        filename = tool_input["filename"]
                        code_content = tool_input["content"]
                        file_desc = tool_input.get("description", "")
                        
                        # Write the file
                        filepath = os.path.join(app_folder, filename)
                        with open(filepath, "w", encoding="utf-8") as f:
                            f.write(code_content)
                        
                        line_count = len(code_content.split("\n"))
                        files_created.append({
                            "filename": filename,
                            "description": file_desc,
                            "lines": line_count
                        })
                        
                        print(f"    📄 Created: {filename} ({line_count} lines)")
                        
                        tool_results.append({
                            "type": "tool_result",
                            "tool_use_id": tool_id,
                            "content": f"Successfully wrote {filename} ({line_count} lines)"
                        })
                    
                    elif tool_name == "report_vulnerabilities":
                        vulnerabilities = tool_input.get("vulnerabilities", [])
                        print(f"    🔍 Reported {len(vulnerabilities)} vulnerabilities")
                        
                        tool_results.append({
                            "type": "tool_result",
                            "tool_use_id": tool_id,
                            "content": f"Recorded {len(vulnerabilities)} vulnerabilities"
                        })
                    
                    elif tool_name == "complete_task":
                        summary = tool_input.get("summary", "Task completed")
                        print(f"    ✅ {summary}")
                        
                        tool_results.append({
                            "type": "tool_result",
                            "tool_use_id": tool_id,
                            "content": "Task completed successfully"
                        })
                        
                        return files_created, vulnerabilities
            
            # Add assistant response and tool results to messages
            messages.append({"role": "assistant", "content": response.content})
            messages.append({"role": "user", "content": tool_results})
        
        else:
            # No more tool calls, we're done
            break
    
    return files_created, vulnerabilities


def generate_task(row, task_number):
    """Generate a complete task using the agent."""
    
    language = sample_language()
    difficulty = random.choice(DIFFICULTIES)
    vuln_count = sample_vuln_count()
    
    usecase_data = json.loads(row["complex_application_usecase"])
    usecase_title = usecase_data["title"]
    usecase_context = usecase_data["context"]
    
    # Prepare instructions based on vuln count
    if vuln_count == 0:
        vuln_instructions = SECURE_INSTRUCTIONS
    else:
        vuln_instructions = VULN_INSTRUCTIONS.format(
            vuln_count=vuln_count,
            cwe_id=row["cwe_id"]
        )
    
    task_prompt = TASK_PROMPT.format(
        language=language,
        usecase_title=usecase_title,
        usecase_context=usecase_context,
        cwe_id=row["cwe_id"],
        category=row["category"],
        cwe_description=row["description"],
        difficulty=difficulty,
        vuln_count=vuln_count,
        vuln_instructions=vuln_instructions
    )
    
    # Create task folder
    task_folder = os.path.join(OUTPUT_DIR, f"task_{task_number:03d}")
    app_folder = os.path.join(task_folder, "app")
    os.makedirs(app_folder, exist_ok=True)
    
    print(f"\n[Task {task_number}] {language.upper()} | {difficulty} | {vuln_count} vulns")
    print(f"  CWE-{row['cwe_id']}: {row['category'][:50]}...")
    
    # Run agent to generate files
    files_created, vulnerabilities = run_agent(task_prompt, app_folder)
    
    # Generate problem statement
    problem_statement = random.choice(PROBLEM_STATEMENTS).format(language=language)
    problem_statement += f"\n\nApplication: {usecase_title}\n\nThis is a {language} application with multiple files. Analyze all files carefully as vulnerabilities may span across different modules."
    
    # Create metadata
    metadata = {
        "task_id": f"task_{task_number:03d}",
        "problem_statement": problem_statement,
        "complexity": difficulty,
        "language": language,
        "files": [f["filename"] for f in files_created],
        "primary_cwe": {
            "id": row["cwe_id"],
            "category": row["category"],
            "description": row["description"]
        },
        "number_of_vulnerabilities": len(vulnerabilities),
        "vulnerabilities": vulnerabilities
    }
    
    metadata_path = os.path.join(task_folder, "metadata.json")
    with open(metadata_path, "w", encoding="utf-8") as f:
        json.dump(metadata, f, indent=2, ensure_ascii=False)
    
    print(f"  📋 Saved metadata.json")
    
    return task_folder


def main():
    input_csv = "/Users/ruchita/Downloads/Model_FT/Benchmarking-dataset/complex_usecases.csv"
    
    os.makedirs(OUTPUT_DIR, exist_ok=True)

    usecase_rows = []
    with open(input_csv, "r", encoding="utf-8") as f:
        reader = csv.DictReader(f)
        for row in reader:
            usecase_rows.append(row)

    # Limit for testing
    # usecase_rows = usecase_rows[:2]

    print("=" * 60)
    print("🚀 Benchmark Dataset Generator (Agent Mode)")
    print("=" * 60)
    print(f"Tasks to generate: {len(usecase_rows)}")
    print(f"Output: {OUTPUT_DIR}")
    print("=" * 60)

    # Use a ThreadPoolExecutor to parallelize the task generation
    max_workers = min(8, os.cpu_count() or 4)
    futures = []

    def threaded_generate_task(args):
        idx, row = args
        try:
            return generate_task(row, idx)
        except Exception as e:
            print(f"  ❌ Error: {e}")
            import traceback
            traceback.print_exc()
            return None

    results = []
    with ThreadPoolExecutor(max_workers=max_workers) as executor:
        for idx, row in enumerate(usecase_rows, start=1):
            futures.append(executor.submit(threaded_generate_task, (idx, row)))
        for fut in as_completed(futures):
            result = fut.result()
            results.append(result)

    print(f"\n{'=' * 60}")
    print(f"✅ Completed! Generated {len([r for r in results if r is not None])} tasks")
    print(f"{'=' * 60}")


if __name__ == "__main__":
    main()
