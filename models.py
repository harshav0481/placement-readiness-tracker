from flask_sqlalchemy import SQLAlchemy
from flask_login import UserMixin


db = SQLAlchemy()


class Student(UserMixin, db.Model):
    """Main user: name, email, roll, password_hash, github, linkedin, is_admin."""
    __tablename__ = "student"

    id = db.Column(db.Integer, primary_key=True)
    name = db.Column(db.String(120), nullable=False)
    email = db.Column(db.String(120), unique=True, nullable=False)
    roll_number = db.Column(db.String(50), unique=True, nullable=False)
    password_hash = db.Column(db.String(255), nullable=False)
    github = db.Column(db.String(255))
    linkedin = db.Column(db.String(255))
    is_admin = db.Column(db.Boolean, default=False)

    skill_profile = db.relationship("SkillProfile", backref="student", uselist=False)
    coding_profile = db.relationship("CodingProfile", backref="student", uselist=False)
    resume = db.relationship("Resume", backref="student", uselist=False)
    projects = db.relationship("Project", backref="student", lazy=True)
    mock_interviews = db.relationship("MockInterview", backref="student", lazy=True)
    activity_logs = db.relationship(
        "ActivityLog",
        backref="student",
        order_by="ActivityLog.timestamp.desc()",
        lazy=True,
    )
    solved_questions = db.relationship(
        "SolvedQuestion",
        backref="student",
        lazy=True,
        foreign_keys="SolvedQuestion.student_id",
    )
    solved_soft_skills = db.relationship(
        "SolvedSoftSkill",
        backref="student",
        lazy=True,
        foreign_keys="SolvedSoftSkill.student_id",
    )


class SkillProfile(db.Model):
    """Aptitude score (0–100) for readiness calculation."""
    __tablename__ = "skill_profile"

    id = db.Column(db.Integer, primary_key=True)
    aptitude_score = db.Column(db.Integer, default=0)

    student_id = db.Column(db.Integer, db.ForeignKey("student.id"), nullable=False)


class CodingProfile(db.Model):
    """Coding platforms and total problems for readiness (Coding 20%)."""
    __tablename__ = "coding_profile"

    id = db.Column(db.Integer, primary_key=True)
    leetcode_username = db.Column(db.String(120))
    hackerrank_username = db.Column(db.String(120))
    codechef_username = db.Column(db.String(120))
    total_problems = db.Column(db.Integer, default=0)

    student_id = db.Column(db.Integer, db.ForeignKey("student.id"), nullable=False)


class DSAQuestion(db.Model):
    """Curated DSA question: title, difficulty, company, topic, description."""
    __tablename__ = "dsa_question"

    id = db.Column(db.Integer, primary_key=True)
    title = db.Column(db.String(200), nullable=False)
    difficulty = db.Column(db.String(20), nullable=False)  # Easy, Medium, Hard
    company = db.Column(db.String(100), nullable=False)
    topic = db.Column(db.String(100))
    description = db.Column(db.Text)

    solved_by = db.relationship(
        "SolvedQuestion",
        backref="question",
        lazy=True,
    )


class SolvedQuestion(db.Model):
    """Tracks which student has solved which DSA question."""
    __tablename__ = "solved_question"
    __table_args__ = (db.UniqueConstraint("student_id", "question_id", name="uq_student_question"),)

    id = db.Column(db.Integer, primary_key=True)
    student_id = db.Column(db.Integer, db.ForeignKey("student.id"), nullable=False)
    question_id = db.Column(db.Integer, db.ForeignKey("dsa_question.id"), nullable=False)


class Resume(db.Model):
    """Resume PDF + ATS score, missing_sections, recommendations."""
    __tablename__ = "resume"

    id = db.Column(db.Integer, primary_key=True)
    student_id = db.Column(db.Integer, db.ForeignKey("student.id"), nullable=False)
    file_path = db.Column(db.String(255))
    ats_score = db.Column(db.Integer)  # 0–100
    missing_sections = db.Column(db.Text)  # JSON or comma-separated
    recommendations = db.Column(db.Text)
    last_updated = db.Column(db.DateTime)


class Project(db.Model):
    """Student project: title, description, tech_stack, github_link."""
    __tablename__ = "project"

    id = db.Column(db.Integer, primary_key=True)
    student_id = db.Column(db.Integer, db.ForeignKey("student.id"), nullable=False)
    title = db.Column(db.String(200), nullable=False)
    description = db.Column(db.Text)
    tech_stack = db.Column(db.String(255))
    github_link = db.Column(db.String(255))


class MockInterview(db.Model):
    """Mock interview: company, rating, feedback."""
    __tablename__ = "mock_interview"

    id = db.Column(db.Integer, primary_key=True)
    student_id = db.Column(db.Integer, db.ForeignKey("student.id"), nullable=False)
    company = db.Column(db.String(200))
    rating = db.Column(db.Integer, default=0)  # 1–5
    feedback = db.Column(db.Text)


class SoftSkillQuestion(db.Model):
    """MCQ for soft skills / aptitude: company, category, difficulty."""
    __tablename__ = "soft_skill_question"

    id = db.Column(db.Integer, primary_key=True)
    question_text = db.Column(db.Text, nullable=False)
    option_a = db.Column(db.String(500), nullable=False)
    option_b = db.Column(db.String(500), nullable=False)
    option_c = db.Column(db.String(500), nullable=False)
    option_d = db.Column(db.String(500), nullable=False)
    correct_answer = db.Column(db.String(10), nullable=False)  # A, B, C, or D
    category = db.Column(db.String(50), nullable=False)  # Arithmetic, Grammar, Reasoning, Puzzles
    difficulty = db.Column(db.String(20), nullable=False)  # Easy, Medium, Hard
    company = db.Column(db.String(50), nullable=False)  # Infosys, TCS, Wipro

    attempts = db.relationship("SolvedSoftSkill", backref="question", lazy=True)


class SolvedSoftSkill(db.Model):
    """Tracks each attempt at a soft skill question: student_id, question_id, is_correct."""
    __tablename__ = "solved_soft_skill"

    id = db.Column(db.Integer, primary_key=True)
    student_id = db.Column(db.Integer, db.ForeignKey("student.id"), nullable=False)
    question_id = db.Column(db.Integer, db.ForeignKey("soft_skill_question.id"), nullable=False)
    is_correct = db.Column(db.Boolean, nullable=False)


class ActivityLog(db.Model):
    """Activity log: timestamp, text."""
    __tablename__ = "activity_log"

    id = db.Column(db.Integer, primary_key=True)
    student_id = db.Column(db.Integer, db.ForeignKey("student.id"), nullable=False)
    timestamp = db.Column(db.DateTime, nullable=False)
    activity_text = db.Column(db.String(255), nullable=False)
