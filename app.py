"""
Placement Readiness Platform — Flask full-stack app.
Run: pip install -r requirements.txt && python app.py
"""
import os
import json
from datetime import datetime

from flask import (
    Flask,
    render_template,
    redirect,
    url_for,
    request,
    flash,
    send_from_directory,
    session,
)
from flask_login import (
    LoginManager,
    login_user,
    login_required,
    logout_user,
    current_user,
)
from werkzeug.security import generate_password_hash, check_password_hash

from config import Config
from models import (
    db,
    Student,
    SkillProfile,
    CodingProfile,
    DSAQuestion,
    SolvedQuestion,
    SoftSkillQuestion,
    SolvedSoftSkill,
    Resume,
    Project,
    MockInterview,
    ActivityLog,
)
from seed_dsa import seed_dsa_questions
from seed_softskills import seed_soft_skill_questions
from ats import analyze_resume


def create_app():
    app = Flask(__name__)
    app.config.from_object(Config)
    db.init_app(app)
    os.makedirs(app.config["UPLOAD_FOLDER"], exist_ok=True)

    login_manager = LoginManager(app)
    login_manager.login_view = "login"

    @login_manager.user_loader
    def load_user(user_id):
        return Student.query.get(int(user_id))

    with app.app_context():
        db.create_all()
        seed_dsa_questions(app)
        seed_soft_skill_questions(app)

    # -------- Helpers -------- #

    def clamp_int(value, minimum=0, maximum=None):
        try:
            v = int(value)
        except (TypeError, ValueError):
            return minimum
        if maximum is not None:
            v = max(minimum, min(maximum, v))
        else:
            v = max(minimum, v)
        return v

    def allowed_resume_file(filename: str) -> bool:
        return "." in filename and filename.rsplit(".", 1)[1].lower() == "pdf"

    def log_activity(student: Student, text: str) -> None:
        entry = ActivityLog(
            student_id=student.id,
            timestamp=datetime.utcnow(),
            activity_text=text,
        )
        db.session.add(entry)

    def get_dsa_breakdown(student: Student):
        """Return dict easy, medium, hard counts from SolvedQuestion."""
        solved_ids = [sq.question_id for sq in (student.solved_questions or [])]
        if not solved_ids:
            return {"easy": 0, "medium": 0, "hard": 0}
        questions = DSAQuestion.query.filter(DSAQuestion.id.in_(solved_ids)).all()
        easy = sum(1 for q in questions if q.difficulty == "Easy")
        medium = sum(1 for q in questions if q.difficulty == "Medium")
        hard = sum(1 for q in questions if q.difficulty == "Hard")
        return {"easy": easy, "medium": medium, "hard": hard}

    def calculate_dsa_score(student: Student) -> tuple:
        """
        DSA score: Easy=1, Medium=2, Hard=3 points; normalize to 0–100.
        Assume 1000 points = 100% for normalization.
        """
        breakdown = get_dsa_breakdown(student)
        easy, medium, hard = breakdown["easy"], breakdown["medium"], breakdown["hard"]
        raw = easy * 1 + medium * 2 + hard * 3
        normalized = min(100, round((raw / 1000.0) * 100, 2))
        return normalized, breakdown

    def calculate_coding_score(coding: CodingProfile | None) -> float:
        if not coding:
            return 0
        total = max(0, coding.total_problems or 0)
        return min(100, round((total / 500.0) * 100, 2))

    def calculate_resume_ats_score(resume: Resume | None) -> float:
        if not resume or resume.ats_score is None:
            return 0
        return max(0, min(100, resume.ats_score))

    def calculate_project_score(projects: list) -> float:
        count = len(projects or [])
        return min(100, count * 20)

    def calculate_mock_score(mock_list: list) -> float:
        if not mock_list:
            return 0
        ratings = [max(0, min(5, m.rating or 0)) for m in mock_list if m.rating is not None]
        if not ratings:
            return 0
        return round((sum(ratings) / len(ratings)) / 5.0 * 100, 2)

    def calculate_soft_skill_score(student: Student) -> float:
        """Correct Easy=1, Medium=2, Hard=3; normalize to 0-100 (1000 points = 100%)."""
        attempts = student.solved_soft_skills or []
        if not attempts:
            return 0
        correct_attempts = [a for a in attempts if a.is_correct]
        if not correct_attempts:
            return 0
        q_ids = [a.question_id for a in correct_attempts]
        questions = SoftSkillQuestion.query.filter(SoftSkillQuestion.id.in_(q_ids)).all()
        points = 0
        for q in questions:
            if q.difficulty == "Easy":
                points += 1
            elif q.difficulty == "Medium":
                points += 2
            else:
                points += 3
        return min(100, round((points / 1000.0) * 100, 2))

    def calculate_readiness(student: Student):
        """
        DSA 25%, Resume ATS 15%, Projects 10%, Mock 10%, Soft Skills 20%, Coding 10%, Aptitude 10%.
        Weak areas: DSA, Resume, Soft Skills (and others < 50).
        """
        skill = student.skill_profile
        aptitude_score = clamp_int(skill.aptitude_score, 0, 100) if skill else 0
        dsa_score, dsa_breakdown = calculate_dsa_score(student)
        coding_score = calculate_coding_score(student.coding_profile)
        resume_score = calculate_resume_ats_score(student.resume)
        project_score = calculate_project_score(student.projects)
        mock_score = calculate_mock_score(student.mock_interviews)
        soft_skill_score = calculate_soft_skill_score(student)

        readiness = (
            dsa_score * 0.25
            + resume_score * 0.15
            + project_score * 0.10
            + mock_score * 0.10
            + soft_skill_score * 0.20
            + coding_score * 0.10
            + aptitude_score * 0.10
        )
        readiness_percent = max(0, min(100, round(readiness, 2)))

        weak_areas = []
        if dsa_score < 50:
            weak_areas.append("DSA")
        if resume_score < 50:
            weak_areas.append("Resume")
        if soft_skill_score < 50:
            weak_areas.append("Soft Skills")
        if aptitude_score < 50:
            weak_areas.append("Aptitude")
        if coding_score < 50:
            weak_areas.append("Coding")
        if project_score < 50:
            weak_areas.append("Projects")
        if mock_score < 50:
            weak_areas.append("Mock Interviews")

        component_scores = {
            "aptitude": aptitude_score,
            "dsa": dsa_score,
            "coding": coding_score,
            "resume": resume_score,
            "projects": project_score,
            "mock": mock_score,
            "soft_skills": soft_skill_score,
        }
        return readiness_percent, weak_areas, component_scores, dsa_breakdown

    # -------- Routes -------- #

    @app.route("/")
    def index():
        if current_user.is_authenticated:
            return redirect(url_for("dashboard"))
        return redirect(url_for("login"))

    @app.route("/register", methods=["GET", "POST"])
    def register():
        if current_user.is_authenticated:
            return redirect(url_for("dashboard"))
        if request.method == "POST":
            name = request.form.get("name", "").strip()
            email = request.form.get("email", "").strip()
            roll_number = request.form.get("roll_number", "").strip()
            password = request.form.get("password")
            github = request.form.get("github", "").strip()
            linkedin = request.form.get("linkedin", "").strip()
            if not all([name, email, roll_number, password]):
                flash("Please fill out all required fields.", "danger")
                return render_template("register.html")
            if Student.query.filter_by(email=email).first():
                flash("Email is already registered. Please log in.", "warning")
                return redirect(url_for("login"))
            if Student.query.filter_by(roll_number=roll_number).first():
                flash("Roll number is already registered.", "warning")
                return redirect(url_for("login"))
            new_student = Student(
                name=name,
                email=email,
                roll_number=roll_number,
                password_hash=generate_password_hash(password),
                github=github or None,
                linkedin=linkedin or None,
            )
            db.session.add(new_student)
            db.session.commit()
            flash("Registration successful! Please log in.", "success")
            return redirect(url_for("login"))
        return render_template("register.html")

    @app.route("/login", methods=["GET", "POST"])
    def login():
        if current_user.is_authenticated:
            return redirect(url_for("dashboard"))
        if request.method == "POST":
            email = request.form.get("email", "").strip()
            password = request.form.get("password")
            student = Student.query.filter_by(email=email).first()
            if student and check_password_hash(student.password_hash, password):
                login_user(student)
                flash("Logged in successfully.", "success")
                return redirect(request.args.get("next") or url_for("dashboard"))
            flash("Invalid email or password.", "danger")
        return render_template("login.html")

    @app.route("/logout")
    @login_required
    def logout():
        logout_user()
        flash("You have been logged out.", "info")
        return redirect(url_for("login"))

    @app.route("/dashboard")
    @login_required
    def dashboard():
        student = current_user
        readiness, weak_areas, component_scores, dsa_breakdown = calculate_readiness(student)
        recent_activities = (student.activity_logs or [])[:10]
        resume = student.resume
        projects_list = student.projects or []
        mocks = student.mock_interviews or []
        coding = student.coding_profile
        soft_skill_score = calculate_soft_skill_score(student)
        return render_template(
            "dashboard.html",
            student=student,
            readiness=readiness,
            weak_areas=weak_areas,
            component_scores=component_scores,
            dsa_breakdown=dsa_breakdown,
            activities=recent_activities,
            resume=resume,
            projects=projects_list,
            mocks=mocks,
            coding=coding,
            soft_skill_score=soft_skill_score,
        )

    @app.route("/dsa", methods=["GET", "POST"])
    @login_required
    def dsa():
        student = current_user
        if request.method == "POST":
            question_id = request.form.get("question_id")
            if question_id:
                qid = clamp_int(question_id, 1)
                existing = SolvedQuestion.query.filter_by(
                    student_id=student.id, question_id=qid
                ).first()
                if not existing and DSAQuestion.query.get(qid):
                    db.session.add(SolvedQuestion(student_id=student.id, question_id=qid))
                    log_activity(student, "Marked a DSA question as solved.")
                    db.session.commit()
                    flash("Question marked as solved.", "success")
                elif existing:
                    flash("You had already marked this as solved.", "info")
            return redirect(url_for("dsa"))

        company = request.args.get("company", "").strip()
        difficulty = request.args.get("difficulty", "").strip()
        query = DSAQuestion.query
        if company:
            query = query.filter(DSAQuestion.company == company)
        if difficulty:
            query = query.filter(DSAQuestion.difficulty == difficulty)
        questions = query.order_by(DSAQuestion.company, DSAQuestion.difficulty).all()
        solved_ids = {sq.question_id for sq in (student.solved_questions or [])}
        dsa_score, breakdown = calculate_dsa_score(student)
        companies = db.session.query(DSAQuestion.company).distinct().order_by(DSAQuestion.company).all()
        companies = [c[0] for c in companies]
        return render_template(
            "dsa.html",
            questions=questions,
            solved_ids=solved_ids,
            dsa_score=dsa_score,
            breakdown=breakdown,
            companies=companies,
            selected_company=company,
            selected_difficulty=difficulty,
        )

    @app.route("/softskills", methods=["GET", "POST"])
    @login_required
    def softskills():
        if request.method == "POST":
            company = request.form.get("company", "").strip()
            category = request.form.get("category", "").strip()
            difficulty = request.form.get("difficulty", "").strip()
            if not company or not category or not difficulty:
                flash("Please select Company, Category, and Difficulty.", "danger")
                return redirect(url_for("softskills"))
            query = SoftSkillQuestion.query.filter(
                SoftSkillQuestion.company == company,
                SoftSkillQuestion.category == category,
                SoftSkillQuestion.difficulty == difficulty,
            )
            questions = query.all()
            if not questions:
                flash("No questions found for this combination. Try another.", "warning")
                return redirect(url_for("softskills"))
            session["soft_skill_ids"] = [q.id for q in questions]
            return redirect(url_for("softskills_practice", index=0))
        return render_template("softskills.html")

    @app.route("/softskills/practice", methods=["GET", "POST"])
    @login_required
    def softskills_practice():
        student = current_user
        ids = session.get("soft_skill_ids") or []
        index = clamp_int(request.args.get("index"), 0)
        if request.method == "POST":
            index = clamp_int(request.form.get("index"), 0)
            question_id = request.form.get("question_id")
            answer = (request.form.get("answer") or "").strip().upper()
            if not question_id or not answer or answer not in ("A", "B", "C", "D"):
                flash("Please select an option (MCQ required).", "danger")
                if index < len(ids):
                    return redirect(url_for("softskills_practice", index=index))
                return redirect(url_for("softskills"))
            q = SoftSkillQuestion.query.get(clamp_int(question_id, 1))
            if not q:
                flash("Invalid question.", "danger")
                return redirect(url_for("softskills"))
            is_correct = q.correct_answer.upper() == answer
            db.session.add(SolvedSoftSkill(student_id=student.id, question_id=q.id, is_correct=is_correct))
            log_activity(student, "Answered a soft skill question.")
            db.session.commit()
            if is_correct:
                flash("Correct!", "success")
            else:
                flash("Wrong. Correct answer: " + q.correct_answer, "danger")
            next_index = index + 1
            if next_index < len(ids):
                return redirect(url_for("softskills_practice", index=next_index))
            session.pop("soft_skill_ids", None)
            flash("Practice session complete.", "info")
            return redirect(url_for("softskills"))
        if not ids or index >= len(ids):
            session.pop("soft_skill_ids", None)
            return redirect(url_for("softskills"))
        q = SoftSkillQuestion.query.get(ids[index])
        if not q:
            session.pop("soft_skill_ids", None)
            return redirect(url_for("softskills"))
        return render_template(
            "softskills_practice.html",
            question=q,
            index=index,
            total=len(ids),
        )

    @app.route("/resume", methods=["GET", "POST"])
    @login_required
    def resume():
        student = current_user
        resume = student.resume
        if request.method == "POST":
            file = request.files.get("resume_pdf")
            if not file or not file.filename:
                flash("Please choose a PDF file to upload.", "danger")
                return render_template("resume.html", resume=resume)
            if not allowed_resume_file(file.filename):
                flash("Only PDF files are allowed.", "danger")
                return render_template("resume.html", resume=resume)
            filename = f"resume_{student.id}_{int(datetime.utcnow().timestamp())}.pdf"
            save_path = os.path.join(app.config["UPLOAD_FOLDER"], filename)
            file.save(save_path)
            try:
                ats_score, missing_sections, recommendations = analyze_resume(save_path)
            except Exception as e:
                flash(f"Resume analysis failed: {e}. File was saved.", "warning")
                ats_score = None
                missing_sections = []
                recommendations = ["Analysis could not be run. Upload a valid PDF."]
            if resume is None:
                resume = Resume(
                    student_id=student.id,
                    file_path=filename,
                    ats_score=ats_score,
                    missing_sections=",".join(missing_sections) if missing_sections else None,
                    recommendations="\n".join(recommendations) if recommendations else None,
                    last_updated=datetime.utcnow(),
                )
                db.session.add(resume)
            else:
                resume.file_path = filename
                resume.ats_score = ats_score
                resume.missing_sections = ",".join(missing_sections) if missing_sections else None
                resume.recommendations = "\n".join(recommendations) if recommendations else None
                resume.last_updated = datetime.utcnow()
            log_activity(student, "Uploaded resume and ran ATS analysis.")
            db.session.commit()
            flash("Resume uploaded and ATS analysis complete.", "success")
            return redirect(url_for("resume"))

        return render_template("resume.html", resume=resume)

    @app.route("/uploads/<path:filename>")
    @login_required
    def uploaded_file(filename):
        return send_from_directory(app.config["UPLOAD_FOLDER"], filename)

    @app.route("/projects", methods=["GET", "POST"])
    @login_required
    def projects():
        student = current_user
        if request.method == "POST":
            title = request.form.get("title", "").strip()
            description = request.form.get("description", "").strip()
            tech_stack = request.form.get("tech_stack", "").strip()
            github_link = request.form.get("github_link", "").strip()
            if not title:
                flash("Project title is required.", "danger")
                return redirect(url_for("projects"))
            project = Project(
                student_id=student.id,
                title=title,
                description=description or None,
                tech_stack=tech_stack or None,
                github_link=github_link or None,
            )
            db.session.add(project)
            log_activity(student, f"Added project: {title}")
            db.session.commit()
            flash("Project added successfully.", "success")
            return redirect(url_for("projects"))
        projects_list = student.projects or []
        return render_template("projects.html", projects=projects_list)

    @app.route("/mock", methods=["GET", "POST"])
    @login_required
    def mock():
        student = current_user
        if request.method == "POST":
            company = request.form.get("company", "").strip()
            rating = clamp_int(request.form.get("rating"), 1, 5)
            feedback = request.form.get("feedback", "").strip()
            interview = MockInterview(
                student_id=student.id,
                company=company or None,
                rating=rating,
                feedback=feedback or None,
            )
            db.session.add(interview)
            log_activity(student, f"Logged mock interview: {company or 'Company'}")
            db.session.commit()
            flash("Mock interview saved.", "success")
            return redirect(url_for("mock"))
        mocks = student.mock_interviews or []
        return render_template("mock.html", mocks=mocks)

    @app.route("/profile", methods=["GET", "POST"])
    @login_required
    def profile():
        student = current_user
        skill = student.skill_profile
        coding = student.coding_profile
        if request.method == "POST":
            name = request.form.get("name", "").strip()
            github = request.form.get("github", "").strip()
            linkedin = request.form.get("linkedin", "").strip()
            aptitude = clamp_int(request.form.get("aptitude_score"), 0, 100)
            total_problems = clamp_int(request.form.get("total_problems"), 0)
            if not name:
                flash("Name is required.", "danger")
                return render_template("profile.html", student=student, skill=skill, coding=coding)
            student.name = name
            student.github = github or None
            student.linkedin = linkedin or None
            if skill is None:
                skill = SkillProfile(student_id=student.id, aptitude_score=aptitude)
                db.session.add(skill)
            else:
                skill.aptitude_score = aptitude
            if coding is None:
                coding = CodingProfile(student_id=student.id, total_problems=total_problems)
                db.session.add(coding)
            else:
                coding.total_problems = total_problems
            log_activity(student, "Updated profile and scores.")
            db.session.commit()
            flash("Profile updated successfully.", "success")
            return redirect(url_for("profile"))
        return render_template("profile.html", student=student, skill=skill, coding=coding)

    @app.route("/admin")
    @login_required
    def admin():
        if not getattr(current_user, "is_admin", False):
            flash("Not authorized to view admin panel.", "danger")
            return redirect(url_for("dashboard"))
        students = Student.query.order_by(Student.name).all()
        student_rows = []
        for s in students:
            readiness, _, components, dsa_breakdown = calculate_readiness(s)
            ats = (s.resume.ats_score if s.resume and s.resume.ats_score is not None else None)
            dsa_score, _ = calculate_dsa_score(s)
            soft_score = calculate_soft_skill_score(s)
            student_rows.append({
                "student": s,
                "readiness": readiness,
                "ats_score": ats,
                "dsa_score": dsa_score,
                "soft_skill_score": soft_score,
                "dsa_breakdown": dsa_breakdown,
                "projects_count": len(s.projects or []),
            })
        return render_template("admin.html", students=student_rows)

    return app


if __name__ == "__main__":
    app = create_app()
    app.run(debug=True, port=5000)
