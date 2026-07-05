import json

from agents.gemini_client import ask_gemini
from prompts.interview_prompt import get_interview_prompt


# =====================================================
# RULE BASED QUESTION BANK
# =====================================================

QUESTION_BANK = {

    "Backend Developer": [

        {
            "id": 1,
            "question": "Explain REST APIs.",
            "topic": "REST API",
            "keywords": [
                "http",
                "client",
                "server",
                "get",
                "post",
                "json"
            ]
        },

        {
            "id": 2,
            "question": "What is Django ORM?",
            "topic": "Django",
            "keywords": [
                "model",
                "database",
                "queryset",
                "migration"
            ]
        },

        {
            "id": 3,
            "question": "What is Docker?",
            "topic": "Docker",
            "keywords": [
                "container",
                "image",
                "dockerfile"
            ]
        },

        {
            "id": 4,
            "question": "Difference between GET and POST?",
            "topic": "HTTP",
            "keywords": [
                "get",
                "post",
                "request",
                "response"
            ]
        },

        {
            "id": 5,
            "question": "Explain SQL Joins.",
            "topic": "SQL",
            "keywords": [
                "join",
                "inner",
                "left",
                "right"
            ]
        },

        {
            "id": 6,
            "question": "What is CI/CD?",
            "topic": "CI/CD",
            "keywords": [
                "continuous integration",
                "continuous deployment",
                "automation"
            ]
        },

        {
            "id": 7,
            "question": "Explain Authentication vs Authorization.",
            "topic": "Security",
            "keywords": [
                "authentication",
                "authorization",
                "login",
                "permissions"
            ]
        },

        {
            "id": 8,
            "question": "What is JWT?",
            "topic": "JWT",
            "keywords": [
                "jwt",
                "token",
                "authentication"
            ]
        },

        {
            "id": 9,
            "question": "Explain MVC and Django MVT.",
            "topic": "Architecture",
            "keywords": [
                "model",
                "view",
                "template"
            ]
        },

        {
            "id": 10,
            "question": "Explain Git branching.",
            "topic": "Git",
            "keywords": [
                "branch",
                "merge",
                "commit"
            ]
        }

    ]

}


# =====================================================
# RULE BASED QUESTION GENERATOR
# =====================================================

def generate_questions_rule_based(

    role,

    question_count

):

    bank = QUESTION_BANK.get(

        role,

        QUESTION_BANK["Backend Developer"]

    )

    return {

        "questions": bank[:int(question_count)],

        "source": "rule_based"

    }


# =====================================================
# GEMINI QUESTION GENERATOR
# =====================================================

def generate_questions(

    resume_profile,

    skill_gap_report,

    interview_type,

    difficulty,

    question_count

):

    try:

        prompt = get_interview_prompt(

            resume_profile["career_level"],

            resume_profile["primary_domain"],

            skill_gap_report["role"],

            skill_gap_report["missing_skills"],

            interview_type,

            difficulty,

            question_count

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

            # -----------------------
            # Normalize Gemini Output
            # -----------------------

            questions = []

            for item in result.get("questions", []):

                if isinstance(item, str):

                    questions.append({

                        "question": item,

                        "topic": "General",

                        "keywords": []

                    })

                else:

                    questions.append({

                        "question": item.get("question", ""),

                        "topic": item.get("topic", "General"),

                        "keywords": item.get("keywords", [])

                    })

            result["questions"] = questions

            result["source"] = "gemini"

            return result

    except Exception as e:

        print("Interview Gemini Error:", e)

    print("Using Rule-Based Interview Generator...")

    return generate_questions_rule_based(

        skill_gap_report["role"],

        question_count

    )
# =====================================================
# RULE BASED INTERVIEW EVALUATION
# =====================================================

def evaluate_interview_rule_based(

    questions,

    answers

):

    total_score = 0

    strengths = []

    weaknesses = []

    detailed_feedback = []

    if not questions or not answers:

        return {

            "score": 0,

            "level": "Not Attempted",

            "feedback": "No interview answers were submitted.",

            "strengths": [],

            "weaknesses": ["Complete the interview first."],

            "source": "rule_based"

        }

    for question, answer in zip(questions, answers):

        # ----------------------------
        # Normalize Question
        # ----------------------------

        if isinstance(question, dict):

            topic = question.get("topic", "General")

            keywords = question.get("keywords", [])

            question_text = question.get("question", "")

        else:

            topic = "General"

            keywords = []

            question_text = str(question)

        answer = answer.lower().strip()

        # ----------------------------
        # Empty Answer
        # ----------------------------

        if answer == "":

            weaknesses.append(

                f"No answer submitted for '{topic}'."

            )

            detailed_feedback.append(

                f"'{question_text}' was left unanswered."

            )

            continue

        # ----------------------------
        # Keyword Matching
        # ----------------------------

        matches = 0

        for keyword in keywords:

            if keyword.lower() in answer:

                matches += 1

        keyword_score = 0

        if len(keywords) > 0:

            keyword_score = (

                matches / len(keywords)

            ) * 70

        # ----------------------------
        # Length Score
        # ----------------------------

        words = len(answer.split())

        length_score = min(words, 30) / 30 * 30

        score = round(

            keyword_score + length_score

        )

        total_score += score

        # ----------------------------
        # Feedback
        # ----------------------------

        if score >= 80:

            strengths.append(

                f"Excellent understanding of {topic}."

            )

        elif score >= 60:

            strengths.append(

                f"Good answer for {topic}."

            )

            weaknesses.append(

                f"Add more technical depth to {topic}."

            )

        elif score >= 40:

            weaknesses.append(

                f"Revise {topic}."

            )

        else:

            weaknesses.append(

                f"Needs significant improvement in {topic}."

            )

        detailed_feedback.append(

            f"{topic}: {score}/100"

        )

    # ----------------------------
    # Final Score
    # ----------------------------

    attempted = len(answers)

    average = 0

    if attempted > 0:

        average = round(

            total_score / attempted

        )

    # ----------------------------
    # Performance Level
    # ----------------------------

    if average >= 90:

        level = "Outstanding"

    elif average >= 80:

        level = "Excellent"

    elif average >= 70:

        level = "Good"

    elif average >= 60:

        level = "Average"

    elif average >= 40:

        level = "Needs Improvement"

    else:

        level = "Poor"

    # ----------------------------
    # Final Feedback
    # ----------------------------

    if average >= 80:

        feedback = (

            "Great job! Your answers demonstrate strong technical understanding."

        )

    elif average >= 60:

        feedback = (

            "Good effort. Strengthen explanations with more technical details and examples."

        )

    else:

        feedback = (

            "Keep practicing. Review the missing topics and try another interview."

        )

    return {

        "score": average,

        "level": level,

        "feedback": feedback,

        "strengths": strengths,

        "weaknesses": weaknesses,

        "details": detailed_feedback,

        "source": "rule_based"

    }
# =====================================================
# OPTIONAL AI EXPERT FEEDBACK
# =====================================================

def evaluate_with_ai(

    questions,

    answers

):

    prompt = f"""
You are a Senior Technical Interviewer.

Evaluate the candidate's interview.

Questions:
{questions}

Answers:
{answers}

Give constructive feedback.

Return ONLY valid JSON.

{{
    "overall_score":85,
    "level":"Good",
    "feedback":"Overall interview feedback.",
    "strengths":[
        "..."
    ],
    "weaknesses":[
        "..."
    ],
    "communication":"Communication feedback",
    "technical_feedback":"Technical feedback",
    "recommendations":[
        "..."
    ]
}}
"""

    try:

        response = ask_gemini(prompt)

        if response:

            cleaned = (

                response
                .replace("```json", "")
                .replace("```", "")
                .strip()

            )

            ai = json.loads(cleaned)

            return {

                "score": ai.get(
                    "overall_score",
                    0
                ),

                "level": ai.get(
                    "level",
                    "Good"
                ),

                "feedback": ai.get(
                    "feedback",
                    ai.get(
                        "technical_feedback",
                        ""
                    )
                ),

                "strengths": ai.get(
                    "strengths",
                    []
                ),

                "weaknesses": ai.get(
                    "weaknesses",
                    []
                ),

                "communication": ai.get(
                    "communication",
                    ""
                ),

                "technical_feedback": ai.get(
                    "technical_feedback",
                    ""
                ),

                "recommendations": ai.get(
                    "recommendations",
                    []
                ),

                "source": "gemini"

            }

    except Exception as e:

        print("Interview AI Feedback Error:", e)

    print("Switching to Rule-Based Evaluation...")

    return evaluate_interview_rule_based(

        questions,

        answers

    )