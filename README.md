# Career Compass Agent 🚀

Career Compass Agent is an AI-powered career guidance platform designed to help students and aspiring professionals understand their current skill set, identify career opportunities, and build a structured learning path toward their goals.

The idea behind this project was to create a single platform that brings together multiple AI-powered career tools instead of requiring users to visit different websites for resume analysis, skill assessment, interview preparation, and roadmap planning.

This project was developed using Python, Flask, Google's Gemini API, HTML, CSS, and JavaScript. It combines rule-based logic with AI-generated insights to provide personalized recommendations while maintaining reliable fallback behavior when AI responses are unavailable.

---

# Problem Statement

Many students struggle with questions like:

- Is my resume good enough?
- What skills am I missing for my dream role?
- What should I learn next?
- How should I prepare for interviews?

Existing platforms usually solve only one of these problems.

Career Compass Agent aims to solve all of them in one integrated application by providing intelligent career guidance through multiple AI agents.

---

# Features

### 📄 Resume Analyzer

- Upload a resume (PDF)
- Extracts resume information
- Evaluates resume quality
- Calculates resume score
- Highlights strengths
- Suggests improvements

---

### 📊 Skill Gap Analyzer

Compares the user's skills against industry requirements for a selected role.

Provides:

- Matching skills
- Missing skills
- Skill match percentage
- High priority skills
- Learning recommendations

---

### 🗺️ Roadmap Generator

Generates a personalized learning roadmap based on:

- Current skills
- Missing skills
- Target role
- Study duration
- Daily study hours

The roadmap includes:

- Weekly learning plan
- Recommended courses
- Portfolio projects
- Milestones
- Motivation

---

### 🎤 Interview Coach

Simulates an interview preparation assistant.

Provides:

- Interview evaluation
- Performance score
- Feedback
- Improvement suggestions
- Candidate level assessment

---

### 📂 Saved Reports

Users can:

- Save generated reports
- View previous reports
- Delete reports

Supported reports:

- Resume Analysis
- Skill Gap Analysis
- Roadmap
- Interview Evaluation

---

# AI Architecture

The project follows a modular multi-agent design.

Each task is handled by a dedicated AI agent.

```
User
   │
   ▼
Flask Application
   │
   ├── Resume Agent
   ├── Skill Gap Agent
   ├── Roadmap Agent
   └── Interview Agent
          │
          ▼
      Gemini API
```

If the AI service is unavailable, rule-based logic ensures that the application continues to function wherever applicable.

---

# Technologies Used

### Backend

- Python
- Flask

### AI

- Google Gemini API

### Frontend

- HTML5
- CSS3
- JavaScript

### Other Tools

- Git
- GitHub

---

# Project Structure

```
Career-Compass-Agent
│
├── agents/
├── prompts/
├── templates/
├── static/
├── screenshots/
├── uploads/
├── app.py
├── requirements.txt
└── README.md
```

---

# Installation

Clone the repository

```bash
git clone https://github.com/maheklalu20-max/Career-Compass-Agent.git
```

Move into the project folder

```bash
cd Career-Compass-Agent
```

Create a virtual environment

```bash
python -m venv venv
```

Activate the environment

Windows

```bash
venv\Scripts\activate
```

Install dependencies

```bash
pip install -r requirements.txt
```

Create a `.env` file and add your Gemini API Key.

Run the application

```bash
python app.py
```

Open your browser

```
http://127.0.0.1:5000
```

---

# Screenshots

Screenshots of the application are available in the **screenshots/** folder.

These include:

- Dashboard
- Resume Analyzer
- Skill Gap Analysis
- Roadmap Generator
- Interview Coach
- Saved Reports

---

# Future Improvements

Some features planned for future versions include:

- User authentication
- Database integration
- Resume version comparison
- AI chat assistant
- PDF report export
- Job recommendation engine
- Resume keyword optimization
- Career progress tracking

---

# Learning Experience

Building this project was an opportunity to explore how AI agents can improve career guidance in a practical way.

Throughout development, I worked on integrating multiple AI-powered modules into a single application while also handling fallback logic, prompt engineering, report generation, and frontend design. One of the biggest challenges was ensuring that AI-generated responses remained structured and reliable enough to be displayed consistently within the application.

This project strengthened my understanding of Flask application development, prompt design, API integration, modular software architecture, and building user-focused AI applications.

---
## 📸 Application Screenshots

### 🚀 Onboarding

![Onboarding](screenshots/onboarding.png)

---

### 🏠 Dashboard

![Dashboard](screenshots/dashboard.png)

---

### 📄 Resume Analyzer

![Resume Analyzer](screenshots/resume_analyzer.png)

---

### 📊 Resume Analysis Result

![Resume Result](screenshots/resume_analyzer_result.png)

---

### 📊 Resume Analysis Details

![Resume Result 2](screenshots/resume_analyzer_result2.png)

---

### 🎯 Skill Gap Analyzer

![Skill Gap](screenshots/skillgap.png)

---

### 📈 Skill Gap Report

![Skill Gap Result](screenshots/skillgap_result.png)

---

### 🗺️ Personalized Roadmap

![Roadmap](screenshots/roadmap_result.png)

---

### 🎤 Interview Evaluation

![Interview](screenshots/interview_result.png)

---

### 💾 Saved Reports

![Saved Reports](screenshots/saved_report.png)
# Author

**Mahek Lalu**

Computer Engineering Student

GitHub:
https://github.com/maheklalu20-max