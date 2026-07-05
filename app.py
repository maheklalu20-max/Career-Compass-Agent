from dotenv import load_dotenv
load_dotenv()
from flask import Flask, render_template, request, redirect, url_for , session
from agents.resume_agent import analyze_resume
from agents.skill_gap_agent import analyze_skill_gap
from agents.roadmap_agent import generate_roadmap
from agents.interview_agent import (
    generate_questions,
    evaluate_interview_rule_based,
    evaluate_with_ai
)
from flask import redirect,url_for
from datetime import datetime
import os
import pdfplumber
import re


app = Flask(__name__)
app.secret_key = "career_compass_secret_key"
saved_reports = []
missing_skills_global = []
latest_resume_report = None
resume_text_global = ""
current_role = ""
journey = {
    "resume": False,
    "skill_gap": False,
    "roadmap": False,
    "interview": False
}

@app.context_processor
def inject_profile():
    return {
        "profile": get_profile()
    }
def get_profile():
    return {
        "name": session.get("name", "Guest"),
        "role": session.get("role", "Not Selected"),
        "experience": session.get("experience", "-"),
        "study_hours": session.get("study_hours", "-")
    }


UPLOAD_FOLDER = "uploads"
os.makedirs(UPLOAD_FOLDER, exist_ok=True)
app.config["UPLOAD_FOLDER"] = UPLOAD_FOLDER

# =========================
# LANDING PAGE
# =========================

@app.route("/")
def home():

    profile_exists = "role" in session

    return render_template(
        "home.html",
        profile_exists=profile_exists
    )
# =========================
# DASHBOARD
# =========================

@app.route("/dashboard")
def dashboard():

    profile = {

        "name": session.get("name", "Guest"),
        "role": session.get("role", "Not Selected"),
        "experience": session.get("experience", "-"),
        "study_hours": session.get("study_hours", "-")

    }

    if profile["role"] == "Not Selected":
        return redirect(url_for("onboarding"))

    completed = sum(journey.values())

    progress = int((completed / 4) * 100)

    return render_template(
        "dashboard.html",
        profile=profile,
        journey=journey,
        progress=progress,
        reports=saved_reports
    )
@app.route("/onboarding", methods=["GET", "POST"])
def onboarding():

    global current_role

    if request.method == "POST":

        session["name"] = request.form["name"]

        session["role"] = request.form["role"]

        session["experience"] = request.form["experience"]

        session["study_hours"] = request.form["study_hours"]

        current_role = session["role"]

        return redirect(url_for("dashboard"))

    return render_template("onboarding.html")

@app.route("/resume", methods=["GET", "POST"])
def resume():

    if request.method == "POST":

        file = request.files.get("resume")

        if not file or file.filename == "":
            return render_template(
                "resume.html",
                error="Please upload a resume PDF."
            )

        # ==========================
        # Save Uploaded PDF
        # ==========================

        filepath = os.path.join(
            app.config["UPLOAD_FOLDER"],
            file.filename
        )

        file.save(filepath)

        # ==========================
        # Extract Resume Text
        # ==========================

        text = ""

        with pdfplumber.open(filepath) as pdf:

            for page in pdf.pages:

                page_text = page.extract_text()

                if page_text:
                    text += page_text

        # ==========================
        # Store Resume Text
        # ==========================

        global resume_text_global
        
        resume_text_global = text

        # ==========================
        # AI Resume Analysis
        # ==========================

        result = analyze_resume(text)

        # ==========================
        # Dashboard Progress
        # ==========================

        journey["resume"] = True

        # ==========================
        # Save Report
        # ==========================

        report = {
            

            "id": len(saved_reports) + 1,

            "type": "Resume Analysis",

            "score": result["score"],

            "strengths": result["strengths"],

            "weaknesses": result["weaknesses"],

            "career_level": result.get(
                "career_level",
                "Not Available"
            ),

            "primary_domain": result.get(
                "primary_domain",
                "Not Available"
            ),

            "main_language": result.get(
                "main_language",
                "Not Available"
            ),

            "framework": result.get(
                "framework",
                "Not Available"
            ),

            "database": result.get(
                "database",
                "Not Available"
            ),

            "career_summary": result.get(
                "career_summary",
                ""
            ),

            "recommendations": result.get(
                "recommendations",
                []
            ),

            "source": result.get(
                "source",
                "rule_based"
            ),

            "resume_text": text,

            "created_at": datetime.now().strftime(
                "%d %b %Y, %I:%M %p"
            ),

            "skills": result.get("skills", [])
        }

        saved_reports.append(report)
        global latest_resume_report

        latest_resume_report = report
        # ==========================
        # Show Result
        # ==========================

        return render_template(

            "resume_result.html",

            resume_text=text,

            created_at=report["created_at"],

            score=report["score"],

            strengths=report["strengths"],

            weaknesses=report["weaknesses"],

            career_level=report["career_level"],

            primary_domain=report["primary_domain"],

            main_language=report["main_language"],

            framework=report["framework"],

            database=report["database"],

            career_summary=report["career_summary"],

            recommendations=report["recommendations"],

            source=report["source"]

        )

    return render_template("resume.html")

@app.route("/skill-gap", methods=["GET", "POST"])
def skill_gap():

    global current_role
    global missing_skills_global

    if request.method == "POST":

        # ----------------------------
        # Get Target Role
        # ----------------------------

        role = request.form["target_role"]

        current_role = role

        # ----------------------------
        # Make sure Resume exists
        # ----------------------------

        if not saved_reports:

            return render_template(

                "skill_gap.html",

                error="Please analyze your resume first."

            )

        # ----------------------------
        # Latest Resume Report
        # ----------------------------

        global latest_resume_report

        profile = latest_resume_report

        if profile is None:

          return render_template(

        "skill_gap.html",

        error="Please analyze your resume first."

    )

        # ----------------------------
        # AI Skill Gap Agent
        # ----------------------------

        result = analyze_skill_gap(

            profile,

            role

        )

        # ----------------------------
        # Dashboard Progress
        # ----------------------------

        journey["skill_gap"] = True

        # ----------------------------
        # Save Missing Skills
        # ----------------------------

        missing_skills_global = result["missing_skills"]

        # ----------------------------
        # Save Report
        # ----------------------------

        report = {

            "id": len(saved_reports) + 1,

            "type": "Skill Gap Analysis",

            "role": role,

            "overall_match": result.get(
                "overall_match",
                0
            ),

            "already_have": result.get(
                "already_have",
                []
            ),

            "missing_skills": result.get(
                "missing_skills",
                []
            ),

            "high_priority": result.get(
                "high_priority",
                []
            ),

            "medium_priority": result.get(
                "medium_priority",
                []
            ),

            "low_priority": result.get(
                "low_priority",
                []
            ),

            "learning_time": result.get(
                "learning_time",
                ""
            ),

            "career_advice": result.get(
                "career_advice",
                ""
            ),

            "source": result.get(
                "source",
                "rule_based"
            ),

            "created_at": datetime.now().strftime(
                "%d %b %Y, %I:%M %p"
            )

        }

        saved_reports.append(report)

        # ----------------------------
        # Result Page
        # ----------------------------

        return render_template(

            "skill_gap_result.html",

            role=role,

            overall_match=report["overall_match"],

            already_have=report["already_have"],

            missing=report["missing_skills"],

            high_priority=report["high_priority"],

            medium_priority=report["medium_priority"],

            low_priority=report["low_priority"],

            learning_time=report["learning_time"],

            career_advice=report["career_advice"],

            source=report["source"]

        )

    return render_template("skill_gap.html")

# =========================
# ROADMAP AGENT
# =========================



@app.route("/roadmap", methods=["GET", "POST"])
def roadmap():

    if request.method == "POST":

        duration = request.form["duration"]

        study_hours = int(request.form["study_hours"])

        # -----------------------------
        # Find Latest Resume Report
        # -----------------------------

        resume_profile = None

        for report in reversed(saved_reports):

            if report["type"] == "Resume Analysis":

                resume_profile = report
                break

        # -----------------------------
        # Find Latest Skill Gap Report
        # -----------------------------

        skill_gap_report = None

        for report in reversed(saved_reports):

            if report["type"] == "Skill Gap Analysis":

                skill_gap_report = report
                break

        # -----------------------------
        # Validation
        # -----------------------------

        if resume_profile is None:

            return render_template(

                "roadmap.html",

                error="Please analyze your resume first."

            )

        if skill_gap_report is None:

            return render_template(

                "roadmap.html",

                error="Please complete Skill Gap Analysis first."

            )

        # -----------------------------
        # Generate Roadmap
        # -----------------------------

        result = generate_roadmap(

            resume_profile,

            skill_gap_report,

            skill_gap_report["role"],

            duration,

            study_hours

        )

        journey["roadmap"] = True

        # -----------------------------
        # Save Report
        # -----------------------------

        report = {

            "id": len(saved_reports) + 1,

            "type": "Roadmap",

            "role": skill_gap_report["role"],

            "duration": duration,

            "study_hours": study_hours,

            "roadmap": result.get("roadmap", []),

            "courses": result.get("courses", []),

            "projects": result.get("projects", []),

            "milestones": result.get("milestones", []),

            "motivation": result.get("motivation", ""),

            "source": result.get("source", "rule_based"),

            "created_at": datetime.now().strftime(
                "%d %b %Y, %I:%M %p"
            )

        }

        saved_reports.append(report)

        return render_template(

            "roadmap_result.html",

            role=report["role"],

            duration=report["duration"],

            roadmap=report["roadmap"],

            courses=report["courses"],

            projects=report["projects"],

            milestones=report["milestones"],

            motivation=report["motivation"],

            source=report["source"]

        )

    return render_template("roadmap.html")

# =====================================================
# INTERVIEW COACH AGENT
# =====================================================

@app.route("/interview", methods=["GET", "POST"])
def interview():

    role = ""
    interview_type = "Technical"
    difficulty = "Beginner"
    total_questions = 5

    questions = []
    result = None

    show_questions = False

    if request.method == "POST":

        action = request.form.get("action")

        role = request.form.get(
            "role",
            "Backend Developer"
        )

        interview_type = request.form.get(
            "interview_type",
            "Technical"
        )

        difficulty = request.form.get(
            "difficulty",
            "Beginner"
        )

        total_questions = int(
            request.form.get(
                "questions",
                5
            )
        )

        # =====================================
        # Get Resume Report
        # =====================================

        resume_profile = None

        for report in reversed(saved_reports):

            if report["type"] == "Resume Analysis":

                resume_profile = report
                break

        if resume_profile is None:

            return render_template(

                "interview.html",

                error="Please analyze your resume first."

            )

        # =====================================
        # Get Skill Gap Report
        # =====================================

        skill_gap_report = None

        for report in reversed(saved_reports):

            if report["type"] == "Skill Gap Analysis":

                skill_gap_report = report
                break

        if skill_gap_report is None:

            return render_template(

                "interview.html",

                error="Please complete Skill Gap Analysis first."

            )

        # =====================================
        # START INTERVIEW
        # =====================================

        if action == "start":

            result = generate_questions(

                resume_profile,

                skill_gap_report,

                interview_type,

                difficulty,

                total_questions

            )

            questions = result.get(
                "questions",
                []
            )

            show_questions = True

            return render_template(

                "interview.html",

                role=role,

                interview_type=interview_type,

                difficulty=difficulty,

                total_questions=total_questions,

                questions=questions,

                show_questions=True,

                source=result.get(
                    "source",
                    "rule_based"
                )

            )

        # =====================================
        # EVALUATE ANSWERS
        # =====================================

        elif action == "evaluate":

            answers = request.form.getlist(
                "answers"
            )

            use_ai = request.form.get(
                "use_ai",
                "no"
            )

            question_list = request.form.getlist(
                "question"
            )

            if use_ai == "yes":

                result = evaluate_with_ai(

                    question_list,

                    answers

                )

            else:

                result = evaluate_interview_rule_based(

                    question_list,

                    answers

                )

            journey["interview"] = True

            report = {

                "id": len(saved_reports) + 1,

                "type": "Interview Evaluation",

                "role": role,

                "interview_type": interview_type,

                "difficulty": difficulty,

                "questions": len(question_list),

                "score": result["score"],

                "level": result["level"],

                "feedback": result["feedback"],

                "strengths": result.get(
                    "strengths",
                    []
                ),

                "weaknesses": result.get(
                    "weaknesses",
                    []
                ),

                "source": result.get(
                    "source",
                    "rule_based"
                ),

                "created_at": datetime.now().strftime(
                    "%d %b %Y, %I:%M %p"
                )

            }

            saved_reports.append(report)

            return render_template(

                "interview_result.html",

                role=role,

                interview_type=interview_type,

                difficulty=difficulty,

                total_questions=len(question_list),

                score=result["score"],

                level=result["level"],

                feedback=result["feedback"],

                strengths=result.get(
                    "strengths",
                    []
                ),

                weaknesses=result.get(
                    "weaknesses",
                    []
                ),

                source=result.get(
                    "source",
                    "rule_based"
                )

            )

    return render_template(

        "interview.html",

        role=role,

        interview_type=interview_type,

        difficulty=difficulty,

        total_questions=total_questions,

        show_questions=False

    )

# =========================
# SAVED REPORTS
# =========================

@app.route("/reports")
def reports():

    return render_template(
        "reports.html",
       
        reports=saved_reports
    )

@app.route("/report/<int:report_id>")
def view_report(report_id):

    report = next(
        (r for r in saved_reports if r["id"] == report_id),
        None
    )

    if report is None:
        return "Report not found", 404

    return render_template(
        "view_report.html",
        report=report
    )
@app.route("/delete-report/<int:report_id>")
def delete_report(report_id):

    global saved_reports

    saved_reports = [
        r for r in saved_reports
        if r["id"] != report_id
    ]

    return redirect(url_for("reports"))


if __name__ == "__main__":
    app.run(debug=True)