from fastapi import APIRouter, Form, HTTPException
from fastapi.responses import FileResponse
import os
import asyncio
from datetime import datetime

from backend.utils import (
    analyze_jd,
    score_resume,
    extract_text_from_path,
    extract_experience_years,
    extract_qualification
)

from backend.llm import explain_detailed
from backend.report import generate_enterprise_pdf, generate_candidate_pdf

router = APIRouter(prefix="/resume", tags=["Resume Intelligence"])

# =========================================================
# 🔥 IN-MEMORY CACHE (Option A)
# =========================================================

last_analysis_cache = []
last_analysis_meta = {}


# =========================================================
# VERDICT MAPPING
# =========================================================

def map_verdict(score: float) -> str:
    if score >= 80:
        return "Strong Fit"
    elif score >= 60:
        return "Potential"
    else:
        return "Weak Fit"


# =========================================================
# CORE ANALYSIS ENGINE
# =========================================================

async def run_analysis(
    jd: str,
    folder_path: str,
    required_qualification: str,
    required_experience: int,
    consider_qualification: bool,
    consider_experience: bool
):

    if not os.path.exists(folder_path):
        raise HTTPException(status_code=400, detail="Invalid folder path")

    jd_skills, weights = analyze_jd(jd)
    results = []

    for file in os.listdir(folder_path):

        if not file.lower().endswith((".txt", ".pdf")):
            continue

        file_path = os.path.join(folder_path, file)
        resume_text = extract_text_from_path(file_path)

        if not resume_text.strip():
            continue

        # ================= SCORE =================
        final_score, matched, missing = score_resume(
            resume_text,
            jd_skills,
            weights
        )

        recommendation = map_verdict(final_score)

        # ================= EXPERIENCE =================
        candidate_exp = extract_experience_years(resume_text)

        experience_match = (
            candidate_exp >= required_experience
            if required_experience > 0 else True
        )

        detected_qualification = extract_qualification(resume_text)

        qualification_match = (
            required_qualification.lower() in detected_qualification.lower()
            if required_qualification else True
        )

        # ================= LLM =================
        explanation = "AI explanation unavailable."

        try:
            print(f"🔵 Generating LLM explanation for {file}...")

            explanation_text, _ = await asyncio.to_thread(
                explain_detailed,
                jd,
                resume_text[:4000],
                list(matched),
                list(missing),
                required_qualification,
                required_experience
            )

            explanation = explanation_text

        except Exception as e:
            print(f"LLM ERROR for {file}: {e}")

        results.append({
            "name": file,
            "final_score": final_score,
            "matched": list(matched),
            "missing": list(missing),
            "recommendation": recommendation,
            "experience_years": candidate_exp,
            "experience_match": experience_match,
            "qualification_match": qualification_match,
            "explanation": explanation
        })

    return sorted(results, key=lambda x: x["final_score"], reverse=True)


# =========================================================
# ANALYZE (ONLY PLACE WHERE LLM RUNS)
# =========================================================

@router.post("/analyze")
async def analyze_resumes(
    jd: str = Form(...),
    folder_path: str = Form(...),
    required_qualification: str = Form(""),
    required_experience: int = Form(0),
    consider_qualification: bool = Form(False),
    consider_experience: bool = Form(False)
):
    global last_analysis_cache, last_analysis_meta

    results = await run_analysis(
        jd,
        folder_path,
        required_qualification,
        required_experience,
        consider_qualification,
        consider_experience
    )

    # 🔥 STORE CACHE
    last_analysis_cache = results
    last_analysis_meta = {
        "jd": jd,
        "required_qualification": required_qualification,
        "required_experience": required_experience
    }

    return results


# =========================================================
# FULL REPORT DOWNLOAD (NO RE-ANALYSIS)
# =========================================================

@router.post("/export-full-report")
async def export_full_report():

    global last_analysis_cache, last_analysis_meta

    if not last_analysis_cache:
        raise HTTPException(status_code=400, detail="No analysis available. Run Analyze first.")

    pdf_path = generate_enterprise_pdf(
        last_analysis_cache,
        last_analysis_meta.get("jd", ""),
        last_analysis_meta.get("required_qualification", ""),
        last_analysis_meta.get("required_experience", 0)
    )

    if not os.path.exists(pdf_path):
        raise HTTPException(status_code=500, detail="PDF generation failed")

    return FileResponse(
        path=pdf_path,
        filename=os.path.basename(pdf_path),
        media_type="application/pdf"
    )


# =========================================================
# SINGLE CANDIDATE DOWNLOAD (NO RE-ANALYSIS)
# =========================================================

@router.post("/export-candidate-pdf")
async def export_candidate_pdf(name: str = Form(...)):

    global last_analysis_cache, last_analysis_meta

    if not last_analysis_cache:
        raise HTTPException(status_code=400, detail="No analysis available. Run Analyze first.")

    candidate = next((r for r in last_analysis_cache if r["name"] == name), None)

    if not candidate:
        raise HTTPException(status_code=404, detail="Candidate not found")

    pdf_path = generate_candidate_pdf(
        candidate,
        last_analysis_meta.get("jd", ""),
        last_analysis_meta.get("required_qualification", ""),
        last_analysis_meta.get("required_experience", 0)
    )

    if not os.path.exists(pdf_path):
        raise HTTPException(status_code=500, detail="PDF generation failed")

    return FileResponse(
        path=pdf_path,
        filename=os.path.basename(pdf_path),
        media_type="application/pdf"
    )
