"""
ATS Resume scoring using pdfplumber.
Start from 100, deduct per rule. Return score, missing_sections, recommendations.
"""
import re
from typing import Tuple, List


def extract_text_from_pdf(file_path: str) -> str:
    """Extract raw text from PDF using pdfplumber."""
    import pdfplumber
    text_parts = []
    with pdfplumber.open(file_path) as pdf:
        for page in pdf.pages:
            t = page.extract_text()
            if t:
                text_parts.append(t)
    return "\n".join(text_parts) if text_parts else ""


def count_pages(file_path: str) -> int:
    """Return number of pages in PDF."""
    import pdfplumber
    with pdfplumber.open(file_path) as pdf:
        return len(pdf.pages)


def analyze_resume(file_path: str) -> Tuple[int, List[str], List[str]]:
    """
    Analyze resume and return (ats_score, missing_sections, recommendations).
    Rules (start 100):
    - No Skills section → -15
    - No Projects → -15
    - No GitHub → -10
    - No quantified results → -10
    - Resume >2 pages → -10
    - Missing keywords (Python, DSA, SQL, GitHub) → -20
    """
    text = extract_text_from_pdf(file_path).lower()
    pages = count_pages(file_path)
    missing_sections = []
    recommendations = []
    score = 100

    # Skills section
    if not re.search(r"\bskills?\b|technical\s+skills|technologies?", text, re.I):
        score -= 15
        missing_sections.append("Skills")
        recommendations.append("Add a clear Skills or Technical Skills section listing technologies and tools.")
    else:
        pass  # has skills

    # Projects
    if not re.search(r"\bprojects?\b|experience|work\s+experience|internship", text, re.I):
        score -= 15
        missing_sections.append("Projects")
        recommendations.append("Include a Projects or Experience section with concrete project descriptions.")
    else:
        pass

    # GitHub
    if "github" not in text and "github.com" not in text:
        score -= 10
        missing_sections.append("GitHub")
        recommendations.append("Mention GitHub and add your profile or repository links.")
    else:
        pass

    # Quantified results (numbers, %, improved, reduced, etc.)
    has_quantified = bool(
        re.search(r"\d+%|\d+\s*(x|times|users|queries)|increased|decreased|reduced|improved|saved|\d+\s*\+", text, re.I)
    )
    if not has_quantified:
        score -= 10
        missing_sections.append("Quantified results")
        recommendations.append("Add quantified achievements (e.g., 'Improved performance by 40%', 'Served 10k+ users').")
    else:
        pass

    # >2 pages
    if pages > 2:
        score -= 10
        missing_sections.append("Length")
        recommendations.append("Keep resume to 2 pages or less for ATS and recruiter readability.")
    else:
        pass

    # Keywords: Python, DSA, SQL, GitHub (case-insensitive already)
    keywords = ["python", "dsa", "data structures", "sql", "github"]
    found = [k for k in keywords if k in text or "data structure" in text]
    missing_kw = [k for k in keywords if k not in text and (k != "data structures" or "data structure" not in text)]
    if missing_kw:
        score -= 20
        missing_sections.append("Keywords")
        recommendations.append(
            "Include relevant keywords where accurate: e.g. Python, DSA/Data Structures, SQL, GitHub."
        )
    else:
        pass

    score = max(0, min(100, score))
    return score, missing_sections, recommendations
