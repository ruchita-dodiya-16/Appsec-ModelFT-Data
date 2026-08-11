use_case_prompt = """
You are a senior security architect responsible for defining business-critical system rules for high-risk, real-world platforms.

Goal:
Generate {num_usecases} highly specific, real-world business intent rules derived from the given CWE.
Each rule must represent a subtle, high-impact business or policy requirement whose violation would cause serious security, safety, financial, or regulatory failure.

Input:
- CWE ID: {cwe_id}
- Vulnerability Category: {category}
- CWE Description: {description}

Instructions:
1. Write rules as business or policy intent, NOT as technical implementation details.
2. Do NOT mention CWE, vulnerabilities, attacks, bugs, or security flaws.
3. Each rule must describe what the system is expected to enforce in the real world.
4. Focus on complex conditions involving timing, ordering, authority, state transitions, approvals, trust boundaries, or irreversible actions.
5. Rules should reflect high-stakes domains such as finance, healthcare, aerospace, industrial control, critical infrastructure, or large-scale platforms.
6. Avoid generic or obvious rules; each rule should capture a nuanced edge case that is easy to miss but dangerous if violated.
7. Write each rule as exactly ONE clear sentence.
8. Each sentence should be concise but expressive (12–25 words).
9. Every rule must be meaningfully different from the others.

Output Format (JSON only):
{{
  "business_intent": [
    "<one-line business intent rule>",
    "<one-line business intent rule>",
    "...additional rules..."
  ]
}}

Return only valid JSON. Do not include explanations or markdown.
"""
