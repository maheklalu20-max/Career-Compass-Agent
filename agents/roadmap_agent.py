import json

from agents.gemini_client import ask_gemini
from prompts.roadmap_prompt import get_roadmap_prompt


# =====================================================
# RULE BASED ROADMAP
# =====================================================

def generate_roadmap_rule_based(missing_skills, duration, study_hours):

    if duration == "30":

        roadmap = [
            {
                "week": 1,
                "theme": "Learn Core Skills",
                "plan": [
                    "Learn highest priority skill",
                    "Watch beginner tutorials",
                    "Practice coding exercises"
                ]
            },
            {
                "week": 2,
                "theme": "Practice",
                "plan": [
                    "Solve coding problems",
                    "Read documentation",
                    "Build small examples"
                ]
            },
            {
                "week": 3,
                "theme": "Mini Project",
                "plan": [
                    "Build one portfolio project",
                    "Use GitHub",
                    "Test the application"
                ]
            },
            {
                "week": 4,
                "theme": "Revision",
                "plan": [
                    "Revise everything",
                    "Improve project",
                    "Prepare resume"
                ]
            }
        ]

        milestones = [
            "Complete 20+ study hours",
            "Finish one course",
            "Upload project to GitHub",
            "Complete one portfolio project"
        ]

    else:

        roadmap = [
            {
                "month": 1,
                "theme": "Core Technologies",
                "plan": [
                    "Master fundamentals",
                    "Practice daily"
                ]
            },
            {
                "month": 2,
                "theme": "Projects",
                "plan": [
                    "Build intermediate projects",
                    "Learn deployment"
                ]
            },
            {
                "month": 3,
                "theme": "Job Ready",
                "plan": [
                    "Advanced concepts",
                    "Interview preparation"
                ]
            }
        ]

        milestones = [
            "Complete 60+ study hours",
            "Build two portfolio projects",
            "Deploy one application",
            "Prepare for interviews"
        ]

    courses = missing_skills[:5]

    projects = [
        {
            "name": "Portfolio Website",
            "description": "Create a responsive portfolio website.",
            "skills_applied": [
                "HTML",
                "CSS",
                "JavaScript"
            ]
        },
        {
            "name": "REST API Project",
            "description": "Build a REST API using Django.",
            "skills_applied": [
                "Python",
                "Django",
                "REST API"
            ]
        },
        {
            "name": "Full Stack CRUD App",
            "description": "Build a complete CRUD application.",
            "skills_applied": [
                "Django",
                "SQL",
                "Bootstrap"
            ]
        }
    ]

    return {
        "roadmap": roadmap,
        "courses": courses,
        "projects": projects,
        "milestones": milestones,
        "motivation": f"Stay consistent. Studying {study_hours} hour(s) every day is far more effective than occasional long study sessions.",
        "source": "rule_based"
    }


# =====================================================
# GEMINI ROADMAP
# =====================================================

def generate_roadmap(
    resume_profile,
    skill_gap_report,
    target_role,
    duration,
    study_hours
):

    try:

        prompt = get_roadmap_prompt(
            resume_profile["career_level"],
            resume_profile["primary_domain"],
            skill_gap_report["missing_skills"],
            target_role,
            duration,
            study_hours
        )

        response = ask_gemini(prompt)

        if response:

            cleaned = (
                response
                .replace("```json", "")
                .replace("```", "")
                .strip()
            )

            result = json.loads(cleaned)

            # ==========================================
            # Normalize Weekly Plans
            # ==========================================

            for week in result.get("roadmap", []):

                if isinstance(week, dict):

                    plan = week.get("plan", [])

                    if isinstance(plan, str):
                        week["plan"] = [plan]

            # ==========================================
            # Normalize Courses
            # ==========================================

            courses = []

            for course in result.get("courses", []):

                if isinstance(course, dict):

                    courses.append({
                        "name": course.get("name", ""),
                        "reason": course.get("reason", "")
                    })

                elif isinstance(course, str):

                    courses.append({
                        "name": course,
                        "reason": ""
                    })

            result["courses"] = courses

            # ==========================================
            # Normalize Projects
            # ==========================================

            projects = []

            for project in result.get("projects", []):

                if not isinstance(project, dict):
                    continue

                skills = project.get("skills_applied", [])

                if isinstance(skills, str):

                    skills = [
                        s.strip()
                        for s in skills.split(",")
                    ]

                projects.append({
                    "name": project.get("name", ""),
                    "description": project.get("description", ""),
                    "skills_applied": skills
                })

            result["projects"] = projects

            # ==========================================
            # Normalize Milestones
            # ==========================================

            milestones = []

            for milestone in result.get("milestones", []):

                if isinstance(milestone, str):
                    milestones.append(milestone)

            result["milestones"] = milestones

            result["source"] = "gemini"

            return result

    except Exception as e:

        print("Roadmap Gemini Error:", e)

    print("Using Rule-Based Roadmap...")

    return generate_roadmap_rule_based(
        skill_gap_report["missing_skills"],
        duration,
        study_hours
    )