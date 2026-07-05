import json

from agents.gemini_client import ask_gemini
from prompts.skill_gap_prompt import get_skill_gap_prompt

def analyze_skill_gap_rule_based(resume_text, role):

    resume_text = resume_text.lower()

    ROLE_SKILLS = {

        "Backend Developer": [
            "python",
            "django",
            "sql",
            "git",
            "rest api",
            "docker",
            "aws",
            "ci/cd"
        ],

        "Frontend Developer": [
            "html",
            "css",
            "javascript",
            "bootstrap",
            "react",
            "typescript",
            "next.js"
        ],

        "Full Stack Developer": [
            "html",
            "css",
            "javascript",
            "bootstrap",
            "python",
            "django",
            "sql",
            "git",
            "rest api",
            "docker"
        ],

        "Data Analyst": [
            "excel",
            "sql",
            "python",
            "tableau",
            "power bi",
            "statistics",
            "data visualization"
        ]
    }

    SKILL_ALIASES = {

        "git": [
            "git",
            "github"
        ],

        "sql": [
            "sql",
            "mysql",
            "sqlite"
        ],

        "rest api": [
            "rest api",
            "restful api",
            "django rest framework",
            "drf"
        ],

        "javascript": [
            "javascript",
            "js"
        ],

        "python": [
            "python"
        ],

        "django": [
            "django"
        ],

        "html": [
            "html"
        ],

        "css": [
            "css"
        ],

        "bootstrap": [
            "bootstrap"
        ]
    }

    required_skills = ROLE_SKILLS.get(role, [])

    present = []
    missing = []

    for skill in required_skills:

        aliases = SKILL_ALIASES.get(skill, [skill])

        found = False

        for alias in aliases:

            if alias.lower() in resume_text:
                found = True
                break

        if found:
            present.append(skill)
        else:
            missing.append(skill)

    return {
        "present_skills": present,
        "missing_skills": missing
    }


def analyze_skill_gap(profile, role):

    prompt = get_skill_gap_prompt(

        profile["career_level"],
        profile["primary_domain"],
        profile["main_language"],
        profile["framework"],
        profile["database"],
        profile["career_summary"],
        profile["resume_text"],
        role,
        profile.get("skills", [])
    )

    response = ask_gemini(prompt)

    if response:

        try:

            cleaned = (
                response
                .replace("```json", "")
                .replace("```", "")
                .strip()
            )

            result = json.loads(cleaned)

            result["source"] = "gemini"

            return result

        except Exception as e:

            print("Gemini Skill Gap Error:", e)

    print("Using Rule Based Skill Gap...")

    rule = analyze_skill_gap_rule_based(

        profile["resume_text"],

        role

    )

    return {

        "overall_match": 70,

        "already_have": rule["present_skills"],

        "missing_skills": rule["missing_skills"],

        "high_priority": rule["missing_skills"][:3],

        "medium_priority": rule["missing_skills"][3:5],

        "low_priority": rule["missing_skills"][5:],

        "learning_time": "2-3 Months",

        "career_advice":
        "Complete the missing skills before applying.",

        "source": "rule_based"

    }

    