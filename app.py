import smtplib
from email.mime.text import MIMEText
import requests
from groq import Groq
import sqlite3
from flask import Flask, render_template, request, redirect
from pypdf import PdfReader
import schedule
import threading
import time
def auto_fetch_jobs():

    print("AUTO JOB FETCH STARTED")

    url = ""

    response = requests.get(
        url,
        headers={"User-Agent": "Mozilla/5.0"}
    )

    jobs = response.json()

    conn = sqlite3.connect("students.db")
    cursor = conn.cursor()

    added = 0

    for job in jobs[1:11]:

        title = job.get("position", "Unknown")
        company = job.get("company", "Unknown")

        cursor.execute("""
        INSERT INTO opportunities
        (title, type, skills_required, link)
        VALUES (?, ?, ?, ?)
        """, (
            f"{title} - {company}",
            "Remote Job",
            "Various",
            ""
        ))

        added += 1

    conn.commit()
    conn.close()

    print(f"{added} jobs added automatically")


def scheduler_loop():

    schedule.every(1).minutes.do(auto_fetch_jobs)

    while True:
        schedule.run_pending()
        time.sleep(60)
app = Flask(__name__)

client = Groq(
    api_key="your grog api key"
)
def send_email(receiver_email, recommendation):

    try:

        sender_email = "your email"
        app_password = "your password"

        msg = MIMEText(recommendation)

        msg["Subject"] = "AI Career Recommendation Report"
        msg["From"] = sender_email
        msg["To"] = receiver_email

        server = smtplib.SMTP("smtp.gmail.com", 587)
        server.starttls()

        server.login(sender_email, app_password)

        server.send_message(msg)

        server.quit()

        print("EMAIL SENT SUCCESSFULLY")

    except Exception as e:

        print("EMAIL ERROR:")
        print(e)


def auto_generate_recommendation(student_id):

    print("AUTO RECOMMENDATION STARTED")

    conn = sqlite3.connect("students.db")
    cursor = conn.cursor()

    cursor.execute(
        "SELECT * FROM students WHERE id=?",
        (student_id,)
    )

    student = cursor.fetchone()

    recommendation = f"""
Student: {student[1]}

Skills:
{student[3]}

Suggested Career Path:
Python Developer

Learning Roadmap:
1. Flask
2. SQL
3. APIs
4. Projects
"""

    cursor.execute("""
    INSERT INTO recommendations
    (student_id, recommendation)
    VALUES (?, ?)
    """, (student_id, recommendation))

    conn.commit()
    conn.close()

    print("RECOMMENDATION SAVED")
@app.route("/", methods=["GET", "POST"])
def home():

    if request.method == "POST":

        name = request.form["name"]
        email = request.form["email"]
        skills = request.form["skills"]
        interests = request.form["interests"]
        location = request.form["location"]

        resume_text = ""

        file = request.files.get("resume")

        if file and file.filename:

            reader = PdfReader(file)

            for page in reader.pages:

                text = page.extract_text()

                if text:
                    resume_text += text

        response = client.chat.completions.create(
            model="llama-3.3-70b-versatile",
            messages=[
                {
                    "role": "user",
                    "content": f"""
Extract the technical skills from this resume.

Resume:

{resume_text}

Return only a comma separated list of skills.
"""
                }
            ]
        )

        skills = response.choices[0].message.content

        print("Extracted Skills:")
        print(skills)

        conn = sqlite3.connect("students.db")
        cursor = conn.cursor()

        cursor.execute("""
        INSERT INTO students
        (name, email, skills, interests, location)
        VALUES (?, ?, ?, ?, ?)
        """, (name, email, skills, interests, location))

        student_id = cursor.lastrowid

        print("SENDING TO N8N")

        response = requests.post(
            "http://localhost:5678/webhook-test/ student-register",
            json={
                "name": name,
                "email": email,
                "skills": skills,
                "interests": interests
            }
        )

        print(response.status_code)
        print(response.text)

        conn.commit()
        auto_generate_recommendation(student_id)

        conn.close()

        return redirect("/dashboard")

    return render_template("index.html")

@app.route("/dashboard")
def dashboard():

    conn = sqlite3.connect("students.db")
    cursor = conn.cursor()

    # Students
    cursor.execute("SELECT * FROM students")
    students = cursor.fetchall()

    # Student Count
    cursor.execute("SELECT COUNT(*) FROM students")
    student_count = cursor.fetchone()[0]

    # Opportunity Count
    cursor.execute("SELECT COUNT(*) FROM opportunities")
    opportunity_count = cursor.fetchone()[0]

    # Recommendation Count
    cursor.execute("SELECT COUNT(*) FROM recommendations")
    recommendation_count = cursor.fetchone()[0]

    conn.close()

    return render_template(
        "dashboard.html",
        students=students,
        student_count=student_count,
        opportunity_count=opportunity_count,
        recommendation_count=recommendation_count
    )

@app.route("/opportunities")
def opportunities():

    conn = sqlite3.connect("students.db")
    cursor = conn.cursor()

    cursor.execute("SELECT * FROM opportunities")

    opportunities = cursor.fetchall()

    conn.close()

    return render_template(
        "opportunities.html",
        opportunities=opportunities
    )

@app.route("/recommendations/<int:student_id>")
def recommendations(student_id):

    conn = sqlite3.connect("students.db")
    cursor = conn.cursor()

    cursor.execute(
        "SELECT * FROM students WHERE id=?",
        (student_id,)
    )

    student = cursor.fetchone()

    cursor.execute(
        "SELECT title, type, skills_required FROM opportunities"
    )

    opportunities = cursor.fetchall()

    conn.close()

    if student is None:
        return "Student not found"

    prompt = f"""
You are an expert career advisor and internship mentor.

Student Profile:

Name: {student[1]}
Skills: {student[3]}
Interests: {student[4]}

Available Opportunities:

{opportunities}

Analyze the student profile and all available opportunities.

Provide:

1. Top 5 opportunities ranked by match percentage
2. Match score for each opportunity
3. Why each opportunity is a good fit
4. Missing skills
5. Recommended certifications
6. Recommended projects to build
7. 30-day learning roadmap
8. Interview preparation tips

Format the response with clear headings and bullet points.
"""

    response = client.chat.completions.create(
        model="llama-3.3-70b-versatile",
        messages=[
            {
                "role": "user",
                "content": prompt
            }
        ]
    )

    result = response.choices[0].message.content

    student_email = student[2]

    send_email(
        student_email,
        result
    )

    conn = sqlite3.connect("students.db")
    cursor = conn.cursor()

    cursor.execute("""
    INSERT INTO recommendations
    (student_id, recommendation)
    VALUES (?, ?)
    """, (student_id, result))

    conn.commit()
    conn.close()

    return render_template(
        "recommendation.html",
        result=result,
        student_name=student[1]
    )

@app.route("/history")
def history():

    conn = sqlite3.connect("students.db")
    cursor = conn.cursor()

    cursor.execute("SELECT * FROM recommendations")

    data = cursor.fetchall()

    conn.close()

    return render_template(
    "history.html",
    data=data
)
@app.route("/fetch_jobs")
def fetch_jobs():

    url = "https://remoteok.com/api"

    response = requests.get(
        url,
        headers={"User-Agent": "Mozilla/5.0"}
    )

    jobs = response.json()

    conn = sqlite3.connect("students.db")
    cursor = conn.cursor()

    added = 0

    for job in jobs[1:11]:

        title = job.get("position", "Unknown")

        company = job.get("company", "Unknown")

        cursor.execute("""
        INSERT INTO opportunities
        (title, type, skills_required, link)
        VALUES (?, ?, ?, ?)
        """, (
            f"{title} - {company}",
            "Remote Job",
            "Various",
            ""
        ))

        added += 1

    conn.commit()
    conn.close()

    return redirect("/opportunities")
if __name__ == "__main__":

    threading.Thread(
        target=scheduler_loop,
        daemon=True
    ).start()

    app.run(debug=True)