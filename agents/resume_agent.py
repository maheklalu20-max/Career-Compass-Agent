import json

from agents.gemini_client import ask_gemini
from prompts.resume_prompt import get_resume_prompt


# =====================================================
# RULE-BASED ATS ENGINE
# =====================================================

def analyze_resume_rule_based(text):

    score = 0
    strengths = []
    weaknesses = []

    text = text.lower()

    skill_keywords = [
        "python",
        "java",
        "sql",
        "django",
        "javascript",
        "html",
        "css",
        "bootstrap",
        "git"
    ]

    found_skills = []

    for skill in skill_keywords:

        if skill in text:

            found_skills.append(skill)

    # ---------------- Skills ----------------

    if len(found_skills) >= 5:

        score += 20
        strengths.append("Good technical skillset")

    else:

        weaknesses.append("Add more technical skills")

    # ---------------- Projects ----------------

    if "project" in text:

        score += 20
        strengths.append("Projects section found")

    else:

        weaknesses.append("No projects section")

    # ---------------- Education ----------------

    if "education" in text:

        score += 15
        strengths.append("Education section found")

    else:

        weaknesses.append("Education section missing")

    # ---------------- Experience ----------------

    if "experience" in text or "internship" in text:

        score += 20
        strengths.append("Experience section found")

    else:

        weaknesses.append("Experience section missing")

    # ---------------- Certifications ----------------

    if "certificate" in text or "certification" in text:

        score += 10
        strengths.append("Certifications found")

    else:

        weaknesses.append("Add certifications")

    # ---------------- LinkedIn ----------------

    if "linkedin.com" in text:

        score += 5
        strengths.append("LinkedIn profile included")

    else:

        weaknesses.append("Add LinkedIn profile")

    # ---------------- GitHub ----------------

    if "github.com" in text:

        score += 5
        strengths.append("GitHub profile included")

    else:

        weaknesses.append("Add GitHub profile")

    # ---------------- Contact ----------------

    if "@" in text:

        score += 5
        strengths.append("Contact information available")

    else:

        weaknesses.append("Contact information missing")

    return {

        "score": score,

        "strengths": strengths,

        "weaknesses": weaknesses,

        "skills": found_skills

    }


# =====================================================
# AI RESUME ANALYSIS AGENT
# =====================================================

def analyze_resume(text):

    print("\n==============================")
    print("Resume Analysis Agent Started")
    print("==============================")

    rule_result = analyze_resume_rule_based(text)

    try:

        prompt = get_resume_prompt(text)

        response = ask_gemini(prompt)

        if response:

            cleaned = (
                response
                .replace("```json", "")
                .replace("```", "")
                .strip()
            )

            ai_result = json.loads(cleaned)

            final_result = {

                # Rule Engine
                "score": rule_result["score"],
                "skills": rule_result["skills"],

                # AI Analysis
                "career_level": ai_result.get(
                    "career_level",
                    "Not Available"
                ),

                "primary_domain": ai_result.get(
                    "primary_domain",
                    "Not Available"
                ),

                "main_language": ai_result.get(
                    "main_language",
                    "Not Available"
                ),

                "framework": ai_result.get(
                    "framework",
                    "Not Available"
                ),

                "database": ai_result.get(
                    "database",
                    "Not Available"
                ),

                "strengths": ai_result.get(
                    "strengths",
                    rule_result["strengths"]
                ),

                "weaknesses": ai_result.get(
                    "weaknesses",
                    rule_result["weaknesses"]
                ),

                "recommendations": ai_result.get(
                    "recommendations",
                    []
                ),

                "career_summary": ai_result.get(
                    "career_summary",
                    ""
                ),

                "source": "gemini"

            }

            print("✅ Gemini Career Coach Used")

            return final_result

    except Exception as e:

        print("⚠ Gemini Error:", e)

    print("🛡 Using Rule-Based Resume Analysis")

    return {

        "score": rule_result["score"],

        "skills": rule_result["skills"],

        "strengths": rule_result["strengths"],

        "weaknesses": rule_result["weaknesses"],

        "career_level": "Not Available",

        "primary_domain": "Not Available",

        "main_language": "Not Available",

        "framework": "Not Available",

        "database": "Not Available",

        "recommendations": [],

        "career_summary": "AI Career Coach unavailable. Rule-based ATS analysis was used.",

        "source": "rule_based"

    }