import requests
import re
import time

OLLAMA_URL = "http://localhost:11434/api/generate"
MODEL = "llama3.2:latest"

ENABLE_LLM = True

# Long timeout allowed
LLM_TIMEOUT = 600        # 10 minutes
MAX_RETRIES = 1          # Retry once
MAX_RESUME_CHARS = 4000  # Larger resume context


# =========================================================
# CLEAN RESPONSE
# =========================================================

def clean_response(text: str) -> str:
    text = re.sub(r"\n\s*\n+", "\n\n", text)
    text = re.sub(r"\s{2,}", " ", text)
    return text.strip()


# =========================================================
# EXTRACT VERDICT
# =========================================================

def extract_recommendation(text: str) -> str:
    labels = ["Strong Hire", "Hire", "Borderline", "Reject"]
    for label in labels:
        if re.search(rf"\b{label}\b", text, re.IGNORECASE):
            return label
    return "Review Required"


# =========================================================
# SAFE OLLAMA CALL WITH DEBUG
# =========================================================

def call_ollama(prompt: str):

    for attempt in range(MAX_RETRIES + 1):

        try:
            print(f"\n🔵 Calling Ollama (Attempt {attempt + 1})...")

            response = requests.post(
                OLLAMA_URL,
                json={
                    "model": MODEL,
                    "prompt": prompt,
                    "stream": False,
                    "options": {
                        "temperature": 0.3,
                        "top_p": 0.9,
                        "repeat_penalty": 1.1,
                        "num_predict": 500
                    }
                },
                timeout=LLM_TIMEOUT
            )

            response.raise_for_status()

            data = response.json()
            output = data.get("response", "").strip()

            if not output:
                print("⚠️ Empty response from Ollama.")
                return None

            print("✅ Ollama response received.")
            return output

        except requests.exceptions.Timeout:
            print("⏳ Ollama request timed out.")
            if attempt == MAX_RETRIES:
                return None
            time.sleep(2)

        except requests.exceptions.ConnectionError as e:
            print("❌ Connection Error:", e)
            return None

        except Exception as e:
            print("❌ LLM Error:", e)
            return None

    return None


# =========================================================
# MAIN EXPLANATION FUNCTION
# =========================================================

def explain_detailed(
    jd_text,
    resume_text,
    matched_skills,
    missing_skills,
    required_qualification="",
    required_experience=0
):

    if not ENABLE_LLM:
        return "LLM Disabled", "Review Required"

    resume_excerpt = resume_text[:MAX_RESUME_CHARS]

    prompt = f"""
You are a senior enterprise technical recruiter.

Perform a professional hiring evaluation.

STRICT RULES:
- Use only resume evidence.
- Do not invent skills.
- Be analytical and objective.
- Provide structured professional output.
- Maximum 250 words.

Return EXACT format:

=== EXECUTIVE SUMMARY ===
(3–4 professional sentences evaluating candidate fit)

=== VERIFIED STRENGTHS ===
- Bullet points based on resume

=== IDENTIFIED GAPS ===
- Bullet points based on missing skills

=== EXPERIENCE & QUALIFICATION ASSESSMENT ===
Evaluate if candidate meets expected level.

=== FINAL VERDICT ===
Strong Hire / Hire / Borderline / Reject

------------------------------------------------

JOB DESCRIPTION:
{jd_text}

MATCHED SKILLS:
{matched_skills}

MISSING SKILLS:
{missing_skills}

RESUME CONTENT:
{resume_excerpt}
"""

    raw_text = call_ollama(prompt)

    if not raw_text:
        return "LLM response failed.", "Review Required"

    cleaned = clean_response(raw_text)
    verdict = extract_recommendation(cleaned)

    return cleaned, verdict
