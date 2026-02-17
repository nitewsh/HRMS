import re
import numpy as np
import faiss
import ollama
from PyPDF2 import PdfReader
from sentence_transformers import SentenceTransformer

# ---------- MODELS ----------
embed_model = SentenceTransformer("all-MiniLM-L6-v2")

# ---------- SKILLS ----------
SKILL_DB = [
    "python","sql","pandas","numpy","aws","azure","gcp",
    "docker","kubernetes","linux","git",
    "tensorflow","pytorch","nlp","machine learning","deep learning",
    "react","streamlit","fastapi","flask","mlops"
]

# ---------- PDF ----------
def extract_text_from_path(path):
    reader = PdfReader(path)
    text = ""
    for page in reader.pages:
        text += page.extract_text() or ""
    return text.lower()

# ---------- BASIC NLP ----------
def extract_skills(text):
    found = set()
    for skill in SKILL_DB:
        if skill in text:
            found.add(skill)
    return found

# ---------- JD ANALYSIS ----------
def analyze_jd(jd_text):
    jd_text = jd_text.lower()
    jd_skills = extract_skills(jd_text)

    weights = {}
    for skill in jd_skills:
        if skill in ["aws","azure","gcp","docker","kubernetes","linux"]:
            weights[skill] = 2.0
        elif skill in ["pandas","numpy","sql","python"]:
            weights[skill] = 1.8
        else:
            weights[skill] = 1.0

    return jd_skills, weights

# ---------- SCORING ----------
def score_resume(resume_text, jd_skills, weights):
    resume_skills = extract_skills(resume_text)
    matched = resume_skills & jd_skills
    missing = jd_skills - resume_skills

    total_weight = sum(weights.values()) or 1
    gained = sum(weights[s] for s in matched)

    final_score = round((gained / total_weight) * 100, 2)
    return final_score, matched, missing

# ---------- RADAR ----------
def radar_metrics(score, matched, total_skills):
    skill_match = len(matched) / max(total_skills,1)
    completeness = score / 100
    semantic = score / 100

    return [
        {"metric": "Skill Match", "value": round(skill_match*100,2)},
        {"metric": "Completeness", "value": round(completeness*100,2)},
        {"metric": "Semantic Relevance", "value": round(semantic*100,2)}
    ]

# ---------- EXPERIENCE ----------
def extract_experience_years(text):
    years = re.findall(r"(\d+)\s+years", text)
    return max([int(y) for y in years], default=0)

# ---------- QUALIFICATION ----------
def extract_qualification(text):
    if "b.tech" in text or "btech" in text:
        return "b.tech"
    if "b.com" in text:
        return "b.com"
    if "m.tech" in text:
        return "m.tech"
    if "msc" in text:
        return "msc"
    return "unknown"

# ---------- RAG CORE ----------
def chunk_text(text, chunk_size=250):
    words = text.split()
    return [
        " ".join(words[i:i+chunk_size])
        for i in range(0, len(words), chunk_size)
    ]

def build_vector_store(chunks):
    embeddings = embed_model.encode(chunks)
    index = faiss.IndexFlatL2(embeddings.shape[1])
    index.add(np.array(embeddings))
    return index, embeddings

def retrieve_evidence(resume_text, jd_text):
    chunks = chunk_text(resume_text)
    if len(chunks) == 0:
        return "No evidence found."

    index, _ = build_vector_store(chunks)
    jd_vec = embed_model.encode([jd_text])
    _, ids = index.search(np.array(jd_vec), k=3)

    return "\n".join([chunks[i] for i in ids[0]])

# ---------- EVIDENCE GROUNDED SUMMARY ----------
def llm_summary(name, matched, missing, text,
                consider_experience, min_exp,
                consider_qualification, qualification,
                jd_text):

    exp_years = extract_experience_years(text)
    qual = extract_qualification(text)
    evidence = retrieve_evidence(text, jd_text)

    prompt = f"""
You are an AI hiring assistant.

Job Description:
{jd_text}

Resume Evidence:
{evidence}

Generate a professional hiring analysis using ONLY the evidence above.
Do not invent skills.
"""

    response = ollama.chat(
        model="llama3.2",
        messages=[{"role":"user","content":prompt}]
    )

    summary = response["message"]["content"]

    # Append filters
    summary += "\n\n--- Filters ---\n"

    if consider_experience:
        summary += f"Experience Detected: {exp_years} years\n"
        summary += "✓ Meets requirement\n" if exp_years >= min_exp else "⚠ Does NOT meet requirement\n"

    if consider_qualification:
        summary += f"Qualification Detected: {qual}\n"
        summary += "✓ Meets requirement\n" if qualification.lower() in qual else "⚠ Does NOT meet requirement\n"

    return summary.strip()
