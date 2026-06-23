# AI Student Helper Bot 🎓🤖

## Overview

AI Student Helper Bot is an AI-powered web application designed to help students discover relevant internships, jobs, and career opportunities based on their skills, interests, and resume.

The system uses Artificial Intelligence to analyze student profiles, extract skills from uploaded resumes, recommend suitable opportunities, and generate personalized career guidance.

---

## Features

### Student Registration

* Register students with personal details.
* Store student data securely in SQLite database.

### Resume Upload & Analysis

* Upload PDF resumes.
* Extract resume text automatically using PyPDF.
* AI-powered skill extraction from resumes.

### AI Career Recommendations

* Personalized recommendations using Groq AI.
* Match students with available opportunities.
* Suggest:

  * Suitable roles
  * Missing skills
  * Certifications
  * Projects to build
  * Learning roadmap
  * Interview preparation tips

### Opportunity Management

* Fetch remote jobs automatically from RemoteOK API.
* Store opportunities in SQLite database.
* View available opportunities through the dashboard.

### Recommendation History

* Save all generated recommendations.
* View previous recommendations anytime.

### Dashboard Analytics

* Total Students
* Total Opportunities
* Total Recommendations

### Automation

* Automatic job fetching using scheduler.
* Automatic recommendation generation after student registration.

---

## Tech Stack

### Backend

* Python
* Flask

### Database

* SQLite

### Artificial Intelligence

* Groq API (Llama 3.3 70B)

### Resume Processing

* PyPDF

### Frontend

* HTML
* CSS
* Bootstrap 5

### Automation

* Python Schedule Library

---

## Project Workflow

Student Registration
↓
Resume Upload
↓
Resume Text Extraction
↓
AI Skill Extraction
↓
Student Saved to Database
↓
Opportunity Matching
↓
AI Recommendation Generation
↓
Recommendation Saved
↓
Dashboard Display

---

## Database Structure

### Students Table

| Field     | Description        |
| --------- | ------------------ |
| id        | Student ID         |
| name      | Student Name       |
| email     | Student Email      |
| skills    | Extracted Skills   |
| interests | Student Interests  |
| location  | Preferred Location |

### Opportunities Table

| Field           | Description          |
| --------------- | -------------------- |
| id              | Opportunity ID       |
| title           | Job/Internship Title |
| type            | Opportunity Type     |
| skills_required | Required Skills      |
| link            | Opportunity Link     |

### Recommendations Table

| Field          | Description                 |
| -------------- | --------------------------- |
| id             | Recommendation ID           |
| student_id     | Student Reference           |
| recommendation | AI Generated Recommendation |

---

## Installation

### Clone Repository

```bash
git clone https://github.com/yourusername/ai-student-helper-bot.git
cd ai-student-helper-bot
```

### Install Dependencies

```bash
pip install flask
pip install groq
pip install pypdf
pip install requests
pip install schedule
```

### Run Application

```bash
python app.py
```

Open:

```text
http://127.0.0.1:5000
```

---

## Future Enhancements

* Email notifications
* AI job matching engine
* Resume scoring system
* Student skill gap analysis
* n8n workflow integration
* Cloud deployment
* Admin panel
* Analytics dashboard
* Multi-user authentication

---

## Learning Outcomes

Through this project, I gained practical experience in:

* Python Development
* Flask Web Framework
* Database Management (SQLite)
* REST APIs
* AI Integration
* Prompt Engineering
* Resume Parsing
* Automation Workflows
* Full Stack Application Development

---

## Author

Amit Sharma

B.Tech Internet of Things (IoT)
MITS Gwalior

Passionate about AI, Automation, Python Development, and Building Real-World Applications.
