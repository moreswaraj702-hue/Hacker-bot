import requests
import json
import re


def extract_json(text):
    match = re.search(r'\{.*\}', text, re.DOTALL)
    return match.group(0) if match else None


def call_judge(prompt, model="qwen2.5-coder:3b"):

    try:
        response = requests.post(
            "http://localhost:11434/api/generate",
            json={
                "model": model,
                "prompt": prompt,
                "stream": False
            },
            timeout=30
        )

        response.raise_for_status()

    except requests.exceptions.RequestException as e:
        return {
            "correctness": 0,
            "grounded": False,
            "hallucination": True,
            "explanation": f"Judge request failed: {e}"
        }

    output = response.json().get("response", "")

    try:
        raw_json = extract_json(output)
        if raw_json:
            return json.loads(raw_json)
    except Exception:
        pass

    return {
        "correctness": 0,
        "grounded": False,
        "hallucination": True,
        "explanation": "Failed to parse judge output"
    }

def evaluate_with_llm(query, answer, chunks):

    context = "\n\n".join([
        f"[{c['book']} | Page {c['page']} | {c['heading']}]\n{c['content']}"
        for c in chunks
    ])

    prompt = build_judge_prompt(query, answer, context)

    return call_judge(prompt)


def build_judge_prompt(query, answer, context):
    return f"""
You are an expert evaluator of RAG answers.

Evaluate the answer STRICTLY based on the provided context.

### Criteria:
1. Correctness (0-10)
2. Grounded (true/false)
3. Hallucination (true/false)

Rules:
- Be strict
- Do NOT use outside knowledge
- If not in context → hallucination = true

Return ONLY valid JSON. No extra text.

---

Question:
{query}

Context:
{context}

Answer:
{answer}

---

JSON format:
{{
  "correctness": <0-10>,
  "grounded": <true/false>,
  "hallucination": <true/false>,
  "explanation": "<short reason>"
}}
"""