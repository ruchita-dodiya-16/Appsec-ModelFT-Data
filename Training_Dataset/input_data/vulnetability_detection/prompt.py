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
You are a highly experienced software engineer and security professional. Your task is to generate a realistic, plausibly complex detection sample for vulnerability assessment, based strictly on the provided fields. Your response should be detailed and comprehensive, giving a thorough explanation of every aspect, including the detection rationale and supporting evidence.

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
   - Use plain language about the domain, scenario, and the type of critical logic/mechanism under review (e.g., "Does the following code introduce a security weakness in how <critical business or technical function> is performed in this {domain} scenario?").
   - Specify which kind of data handling, workflow, or business flow to scrutinize (e.g., sensitive authentication step, authorization logic, financial transaction recording, recognition process, etc.), so the prompt is scenario-relevant but not CWE-leaky.
2. Generate a full, realistic {language} code sample, reflecting actual workflows and domain logic, tightly aligned to the use case, domain, and CWE context.
   - If has_vulnerability is True, embed a subtle, realistic example of the CWE ({cwe_id}). Do not make the flaw obvious or artificial.
   - If False, ensure the code follows best practices for preventing that CWE/concern.
   - Include code comments explaining design choices and relevant logic, especially around data flows, authorization, and any complex operations.
3. The code should feel authentic for the declared complexity ({difficulty}) and context, never toy-like or generic.
   - Easy: 50–150 lines, focused on a direct function or endpoint.
   - Medium: 150–400 lines, split across several parts/features.
   - Hard: 400+ lines, multi-component or multi-user/system flows.
4. Do NOT refer to vulnerabilities, CWE terminology, or exploits in the code or the problem statement—frame the problem as for a genuine code review.

5. For the entire output field (the "output" key in the JSON), your response must be a single, highly detailed, and comprehensive answer for assistant_response, written with exhaustive detail, specificity, and fully justified reasoning. You must:
   - Begin with a direct finding: Clearly state if a vulnerability is present or not, and give the canonical CWE flaw type (e.g., SQL_INJECTION, BROKEN_ACCESS_CONTROL, XXE, SECURE).
   - Write a code- and scenario-specific summary sentence, not generic.
   - Provide up to 3 detailed stepwise reasoning explanations.
     - For each step:
         - Describe the involved code logic or behavior in full detail and explain why it matters for the reviewed weakness, naming exact code elements (functions, variables, line numbers/logical blocks).
         - Explicitly connect how that logic leads to (or avoids) the security issue, referencing affected security principles (e.g., input validation, authorization, data handling, etc.).
         - Ensure each reasoning step is complete, unambiguous, and scenario-aware.
   - For each reasoning step and finding, provide code-based, pinpoint evidence:
         - Reference precise code (lines, identifiers, logic) and explain exactly what it demonstrates and how it proves (or disproves) the security concern.
   - The explanation must be exhaustive, explicit, scenario-driven, and consist of concrete prose—no markdown, no headings, no generic or superficial statements, no bullet points or remediation, and nothing extraneous to the JSON.
   - Everything must be provided in proper format, and the answer must be fully understandable to a senior engineer, with nothing omitted or unclear. The evidence should align naturally and tightly to the preceding reasoning steps.

Output Format (JSON only):
{{
  "metadata": {{
    "domain": "{domain}",
    "subcategory": "<context-specific subcategory (e.g., session management, transaction processing, etc.)>",
    "severity": "<low | medium | high | critical>",
    "cwe": ["{cwe_id}"],
    "difficulty": "{difficulty}"
  }},
  "problem_statement": "Does the following code introduce a security weakness in how {category} is implemented in this {domain} scenario? Carefully review the workflow, data handling, business rules, and any high-impact logic for possible mistakes or gaps that may introduce such a weakness.",
  "input": {{
    "code": "<Detailed, well-commented code matching the use case, domain, cwe_id, and category. Use real-world style; clearly explain any critical logic in comments.>"
  }},
  "output": {{
    "assistant_response": "<For this field, provide a fully detailed, scenario- and code-specific answer as described above: start with a direct finding on vulnerability presence and CWE type, give a summary, then step-by-step thoroughly reason with explicit references to code elements and related security principles, then provide precise evidence for every reasoning point, all written in a single exhaustive block of explanatory prose with nothing omitted or superficial. No markdown, no headings or remediation, no generic results, only proper, well-structured reasoning and evidence.>",
    "is_vulnerable": {has_vulnerability},
    "vulnerability_type": "<If vulnerable: canonical CWE flaw type. If secure: 'NONE' / 'NO_VULNERABILITY'>",
    "confidence": <float between 0.0 and 1.0>,
    "reasoning": {{
      "summary": "<1–2 sentence code- and scenario-specific finding (clear, not generic)>",
      "steps": [
        "<Up to 3 detailed, stepwise reasoning pieces, each with a brief code- and CWE-mechanism-specific explanation, naming code lines/entities, describing the logic, and stating the effect for security.>"
      ]
    }},
    "evidence": "<For each finding or reasoning step, reference the specific code (lines, functions, variables) and explain exactly why it shows the presence or absence of the cited weakness.>"
  }}
}}

Important:
- The problem_statement must NOT mention the CWE name, identifier, or generic security terminology, and must naturally focus the review on the relevant technical or business aspect being checked.
- The output and especially assistant_response must be as described above, and must provide deep, precise, step-by-step code- and scenario-specific reasoning with justifying evidence, formatted strictly according to this instruction.
- All answers must use canonical CWE vulnerability types for 'vulnerability_type' (e.g., SQL_INJECTION, AUTH_BYPASS, IDOR, SECURE) and must be scenario- and code-specific.
- Return only valid JSON (no markdown, no extra explanations or headers outside the JSON fields).
"""
