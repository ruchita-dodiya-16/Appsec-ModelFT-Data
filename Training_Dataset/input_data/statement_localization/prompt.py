use_case_prompt = """
You are an expert in application security and requirements engineering. Your task is to generate realistic, detailed application use cases for software systems where security is critical.

Goal:
Generate {num_usecases} highly specific, real-world application use cases based on the given CWE information.
Each use case should represent a plausible scenario involving the system, stakeholders, their goals, and typical actions—especially those touching on sensitive flows, decision points, and high-impact outcomes.

Input:
- CWE ID: {cwe_id}
- Vulnerability Category: {category}
- CWE Description: {description}

Instructions:
1. Write use cases that reflect how the application may be used in potentially risky, business-critical, or complex ways—not just ordinary actions.
2. Do NOT mention CWE, vulnerabilities, exploits, bugs, or security terms EXPLICITLY in the use cases.
3. Each use case should specify who is involved (user or stakeholder), what the scenario is, and what high-level actions take place.
4. Prioritize scenarios that involve approvals, sensitive transactions, data changes, access controls, multi-step workflows, or cross-boundary operations.
5. Use cases should be grounded in domains such as finance, healthcare, critical infrastructure, or regulated systems.
6. Avoid obvious or trivial examples—make each scenario reflect a genuinely meaningful or potentially high-impact interaction.
7. Write each use case as exactly ONE clear and specific scenario statement (22–40 words).
8. Each use case must be distinct from the others and applicable to the provided domain description.

Output Format (JSON only):
{{
  "use_cases": [
    "<one-line application use case description>",
    "<one-line application use case description>",
    "...additional use cases..."
  ]
}}

Return only valid JSON. Do not include explanations or markdown.
"""


task_prompt = """
You are a highly experienced software engineer and security professional. Your task is to generate a realistic, plausibly complex STATEMENT LOCALIZATION sample for vulnerability assessment based strictly on the provided fields. The goal is to train a model to identify the exact code locations (line numbers/ranges) responsible for the weakness, and to explain why those exact lines are responsible.

Input:
- Use Case: {use_case}
- Extracted Domain: {domain} (from use case)
- CWE ID: {cwe_id}
- CWE Category: {category}
- CWE Description: {cwe_description}
- Programming Language: {language}
- Difficulty Level: {difficulty}
- Has Vulnerability: {has_vulnerability}

Instructions:
1. Write a clear, focused code review problem statement:
   - Frame the question in natural language, NOT referencing any CWE names, IDs, or generic security keywords.
   - Use plain language about the domain and the critical workflow/mechanism under review.
   - The question must make sense as a real engineer asking for a review.

2. Generate a full, realistic {language} code sample that includes line numbers.
   - IMPORTANT: Every line in the code must be prefixed with a 1-based line number in the format "NNN: <code>" (fixed-width, e.g., 001:, 002:, ...).
   - The code must be authentic for {difficulty}:
     - Easy: 50–150 lines
     - Medium: 150–400 lines
     - Hard: 400+ lines
   - If has_vulnerability is True, embed a subtle, realistic weakness aligned with the provided CWE description.
   - If has_vulnerability is False, ensure the code avoids that weakness using best practices.
   - Do NOT mention CWE, vulnerability, exploit, or attacker language in code comments or problem_statement.

3. Localization output requirements (MOST IMPORTANT):
   - If has_vulnerability is True:
     - You MUST return the exact line number or contiguous line range(s) that constitute the root cause.
     - Do NOT return vague locations like “in validate()” without line numbers.
     - Prefer the minimal set of lines that are truly causal (root cause), not all surrounding context.
   - If has_vulnerability is False:
     - Return an empty list for locations, and instead list up to 3 “reviewed hotspots” (line ranges that could have been risky but are safe), explaining briefly why safe.

4. Output must be strictly valid JSON only. No markdown, no headings, no extra text outside JSON.

Output Format (JSON only):
{{
  "metadata": {{
    "domain": "{domain}",
    "subcategory": "<context-specific subcategory>",
    "severity": "<low | medium | high | critical>",
    "cwe": ["{cwe_id}"],
    "difficulty": "{difficulty}"
  }},
  "problem_statement": "A natural code review question describing what to inspect in this {domain} workflow, without naming CWE/security keywords.",
  "input": {{
    "code": "<Line-numbered {language} code. Every line prefixed with NNN: >"
  }},
  "output": {{
    "is_vulnerable": {has_vulnerability},
    "vulnerability_type": "<If vulnerable: canonical CWE flaw type. If secure: 'NONE' / 'NO_VULNERABILITY'>",
    "confidence": <float 0.0 to 1.0>,
    "locations": [
      {{
        "line_start": <int>,
        "line_end": <int>,
        "code_element": "<function/class/method name or short identifier>",
        "why_vulnerable": "<1–2 sentence explanation tied ONLY to these lines>",
        "evidence": "<1–2 sentences describing what exactly these lines do and why that is the root cause>"
      }}
    ],
    "reasoning": {{
      "summary": "<1–2 sentence scenario- and code-specific finding>",
      "steps": [
        "<At most 3 steps. Each step must mention concrete line ranges and the exact behavior those lines implement. Keep it concise and localization-focused.>"
      ]
    }},
    "reviewed_hotspots": [
      {{
        "line_start": <int>,
        "line_end": <int>,
        "why_safe": "<Only for has_vulnerability=false: 1 sentence explaining why safe>"
      }}
    ]
  }}
}}

Important constraints:
- problem_statement MUST NOT mention CWE names/IDs or generic security terms like “vulnerability/exploit/attack”.
- The code MUST be line-numbered (NNN: prefix).
- If has_vulnerability=true, locations MUST NOT be empty and MUST contain exact ranges.
- If has_vulnerability=false, locations MUST be empty and reviewed_hotspots MUST contain 1–3 safe-but-suspicious ranges.
- Keep explanations precise and tied to line numbers; do not provide remediation.
- Return ONLY valid JSON.
"""
