import os


basedir = os.path.abspath(os.path.dirname(__file__))


class Config:
    """
    Basic configuration class for the Flask application.
    Uses a SQLite database stored in the project root.
    """

    SECRET_KEY = os.environ.get("SECRET_KEY") or "change-this-secret-key"
    SQLALCHEMY_DATABASE_URI = "sqlite:///" + os.path.join(basedir, "database.db")
    SQLALCHEMY_TRACK_MODIFICATIONS = False

    # File uploads (for resume PDF)
    UPLOAD_FOLDER = os.path.join(basedir, "uploads")
    MAX_CONTENT_LENGTH = 5 * 1024 * 1024  # 5 MB


