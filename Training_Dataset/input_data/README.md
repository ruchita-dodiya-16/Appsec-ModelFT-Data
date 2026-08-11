# Model_FT Training Dataset: Input Data Overview

This document describes how the canonical training dataset is organized for Model_FT, including dataset class definitions, supported languages, target sizes, language distribution, and schema examples.

---

## 1️⃣ Dataset Classes (Canonical)

**There are 4 main tasks (train 4 heads/datasets separately):**
- `vulnerability_detection`: Identify if code is vulnerable and specify the vulnerability type.
- `statement_localization`: Localize vulnerable statement(s) within the code and explain why.
- `business_logic_policy`: Check if business rule compliance is enforced in code.
- `multi_file_long_context`: Identify vulnerabilities or issues that manifest across multiple files or via long-range code context.

**Note:**  
*Each class/task has distinct supervision targets and formats. **Do NOT mix formats between them.***

---

## 2️⃣ Supported Programming Languages (v1)

**Include in v1:**  
Maximizes real-world impact, coverage, and annotation utility.

Supported:
- c
- cpp
- java
- python
- javascript
- typescript
- go
- php

**Exclude in v1:** (add in later versions due to lower CVE density or higher annotation cost)
- rust
- kotlin
- swift
- ruby
- scala

---

## 3️⃣ Dataset Size Targets (Iteration 1)

🎯 **Goal:** Prioritize high-quality signal over dataset scale.

Planned distribution:
```json
{
  "total_examples": 8000,
  "per_class": {
    "vulnerability_detection": 3000,
    "statement_localization": 2000,
    "business_logic_policy": 1500,
    "multi_file_long_context": 1500
  }
}
```

---

## 4️⃣ Language Distribution (Balanced, Realistic)

**Sample split by language per class:**
```json
{
  "c": 0.20,
  "cpp": 0.15,
  "java": 0.15,
  "python": 0.15,
  "javascript": 0.15,
  "typescript": 0.10,
  "go": 0.07,
  "php": 0.03
}
```

**Example (Vulnerability Detection – 3000 samples):**
```json
{
  "c": 600,
  "cpp": 450,
  "java": 450,
  "python": 450,
  "javascript": 450,
  "typescript": 300,
  "go": 210,
  "php": 90
}
```

---

## 5️⃣ Example Schema — Per-Class Formats

### Vulnerability Detection
```json
{
  "task": "vulnerability_detection",
  "language": "python",
  "context": "def login(user, pwd):\n    query = f\"SELECT * FROM users WHERE u='{user}' AND p='{pwd}'\"",
  "instruction": "Analyze the code and determine whether it contains a security vulnerability.",
  "response": {
    "is_vulnerable": true,
    "vulnerability_type": "SQL_INJECTION",
    "confidence": 0.94,
    "reasoning": {
      "summary": "User input is directly embedded into an SQL query.",
      "steps": [
        "User-controlled input is used in query construction",
        "No parameterization or sanitization is applied",
        "This enables SQL injection attacks"
      ]
    },
    "evidence": "The SQL query is constructed using string interpolation with user input."
  }
}
```

```json
{
  "task": "vulnerability_detection",
  "language": "python",
  "context": "cursor.execute('SELECT * FROM users WHERE u=%s AND p=%s', (user, pwd))",
  "instruction": "Analyze the code and determine whether it contains a security vulnerability.",
  "response": {
    "is_vulnerable": false,
    "vulnerability_type": "NONE",
    "confidence": 0.91,
    "reasoning": {
      "summary": "The query uses parameterized inputs.",
      "steps": [
        "User input is passed as parameters",
        "Database driver handles escaping safely"
      ]
    },
    "evidence": "Prepared statement prevents injection."
  }
}
```

---

### Statement Localization
```json
{
  "task": "statement_localization",
  "language": "python",
  "context": {
    "file": "auth.py",
    "code": [
      "1 def check_access(user, resource):",
      "2     if user.is_admin:",
      "3         return True",
      "4     return True"
    ]
  },
  "instruction": "Identify the exact lines responsible for the security vulnerability and explain why.",
  "response": {
    "vulnerable_lines": [4],
    "vulnerability_type": "AUTHORIZATION_BYPASS",
    "reasoning": {
      "summary": "Access is granted without authorization checks.",
      "steps": [
        "Non-admin users reach line 4",
        "Line 4 returns True unconditionally",
        "Authorization logic is bypassed"
      ]
    },
    "impact": "Privilege escalation",
    "confidence": 0.89
  }
}
```

```json
{
  "task": "statement_localization",
  "language": "python",
  "context": {
    "file": "auth.py",
    "code": [
      "1 if user.is_admin:",
      "2     allow()",
      "3 else:",
      "4     deny()"
    ]
  },
  "instruction": "Identify the exact lines responsible for the security vulnerability and explain why.",
  "response": {
    "vulnerable_lines": [],
    "vulnerability_type": "NONE",
    "reasoning": {
      "summary": "Authorization is correctly enforced.",
      "steps": [
        "Admin users are allowed",
        "Non-admin users are denied"
      ]
    },
    "confidence": 0.93
  }
}
```

---

### Business Logic Policy
```json
{
  "task": "business_logic_policy",
  "language": "python",
  "context": {
    "business_rule": "Only account owners can transfer more than $10,000.",
    "code": "def transfer(user, amount):\n    if amount <= 10000:\n        process_transfer()\n    else:\n        process_transfer()"
  },
  "instruction": "Evaluate whether the code correctly enforces the stated business rule.",
  "response": {
    "is_compliant": false,
    "violation_type": "MISSING_AUTHORIZATION_CHECK",
    "reasoning": {
      "summary": "Ownership is not verified for high-value transfers.",
      "steps": [
        "Transfers above $10,000 are allowed",
        "No check ensures the user owns the account",
        "Business rule is violated"
      ]
    },
    "missing_checks": [
      "user == account.owner"
    ],
    "confidence": 0.92
  }
}
```

---

### Multi-File / Long-Context Vulnerability
```json
{
  "task": "multi_file_long_context",
  "language": "python",
  "context": {
    "files": {
      "api.py": "def delete_user(uid): authorize(uid); db.delete(uid)",
      "auth.py": "def authorize(uid): pass"
    }
  },
  "instruction": "Analyze the code across files and identify any security vulnerabilities.",
  "response": {
    "is_vulnerable": true,
    "vulnerability_type": "MISSING_AUTHORIZATION",
    "affected_files": ["api.py", "auth.py"],
    "reasoning": {
      "summary": "Authorization function is empty.",
      "steps": [
        "delete_user calls authorize()",
        "authorize() performs no checks",
        "Deletion proceeds without permission validation"
      ]
    },
    "confidence": 0.9
  }
}
```

---

## Notes

- Keep class and language distinctions strict.
- Update language and schema recommendations as new versions are developed.
- Use these schemas and distributions to guide both dataset curation and model evaluation.

---