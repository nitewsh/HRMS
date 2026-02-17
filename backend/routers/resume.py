from fastapi import APIRouter, Form, HTTPException
import os
import asyncio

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
# SOFT FILTER BLOCK GENERATOR
# =========================================================

def build_soft_filter_block(
    consider_qualification: bool,
    consider_experience: bool,
    qualification_match: bool,
    experience_match: bool
):

    if not consider_qualification and not consider_experience:
        return ""

    block = "\n\n=== SOFT FILTER CHECK ===\n"

    if consider_qualification:
        if qualification_match:
            block += "Qualification Requirement: ✅ Meets Requirement\n"
        else:
            block += "Qualification Requirement: ❌ Does NOT Meet Requirement\n"

    if consider_experience:
        if experience_match:
            block += "Experience Requirement: ✅ Meets Requirement\n"
        else:
            block += "Experience Requirement: ❌ Does NOT Meet Requirement\n"

    return block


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

        # =========================
        # SKILL SCORE
        # =========================

        final_score, matched, missing = score_resume(
            resume_text,
            jd_skills,
            weights
        )

        recommendation = map_verdict(final_score)

        # =========================
        # EXPERIENCE & QUALIFICATION
        # =========================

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

        # =========================
        # LLM EXPLANATION
        # =========================

        explanation = "LLM processing..."

        try:
            print(f"\n🔵 Generating LLM explanation for {file}...")

            explanation_text, llm_verdict = await asyncio.to_thread(
                explain_detailed,
                jd,
                resume_text[:4000],
                list(matched),
                list(missing),
                required_qualification,
                required_experience
            )

            explanation = explanation_text

            print(f"✅ LLM completed for {file}")

        except Exception as e:
            print(f"❌ LLM ERROR for {file}: {e}")
            explanation = "AI explanation unavailable."

        # =========================
        # APPEND SOFT FILTER BLOCK
        # =========================

        soft_filter_block = build_soft_filter_block(
            consider_qualification,
            consider_experience,
            qualification_match,
            experience_match
        )

        explanation = explanation + soft_filter_block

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

    results = sorted(results, key=lambda x: x["final_score"], reverse=True)

    return results


# =========================================================
# ANALYZE ENDPOINT
# =========================================================

@router.post("/analyze")
async def analyze_resumes(
    jd: str = Form(...),
    folder_path: str = Form(...),
    required_qualification: str = Form(""),
    required_experience: int = Form(0),

    # 🔥 NEW CHECKBOX FLAGS
    consider_qualification: bool = Form(False),
    consider_experience: bool = Form(False)
):
    return await run_analysis(
        jd,
        folder_path,
        required_qualification,
        required_experience,
        consider_qualification,
        consider_experience
    )


# =========================================================
# ENTERPRISE PDF EXPORT
# =========================================================

@router.post("/export-enterprise-pdf")
async def export_enterprise_pdf(
    jd: str = Form(...),
    folder_path: str = Form(...),
    required_qualification: str = Form(""),
    required_experience: int = Form(0),
    consider_qualification: bool = Form(False),
    consider_experience: bool = Form(False)
):

    results = await run_analysis(
        jd,
        folder_path,
        required_qualification,
        required_experience,
        consider_qualification,
        consider_experience
    )

    pdf_path = generate_enterprise_pdf(
        results,
        jd,
        required_qualification,
        required_experience
    )

    return {"pdf_path": pdf_path}


# =========================================================
# SINGLE CANDIDATE PDF EXPORT
# =========================================================

@router.post("/export-candidate-pdf")
async def export_candidate_pdf(
    name: str = Form(...),
    jd: str = Form(...),
    folder_path: str = Form(...),
    required_qualification: str = Form(""),
    required_experience: int = Form(0),
    consider_qualification: bool = Form(False),
    consider_experience: bool = Form(False)
):

    results = await run_analysis(
        jd,
        folder_path,
        required_qualification,
        required_experience,
        consider_qualification,
        consider_experience
    )

    candidate = next((r for r in results if r["name"] == name), None)

    if not candidate:
        raise HTTPException(status_code=404, detail="Candidate not found")

    pdf_path = generate_candidate_pdf(
        candidate,
        jd,
        required_qualification,
        required_experience
    )

    return {"pdf_path": pdf_path}
