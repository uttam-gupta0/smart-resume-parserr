# 1. Import Libraries
import re
import fitz  # PyMuPDF
from docx import Document
import spacy
import os

# 2. Load spaCy Model
nlp = spacy.load("en_core_web_sm")

# 3. Define Regex Patterns & Skills
EMAIL_REGEX = r'[a-zA-Z0-9._%+-]+@[a-zA-Z0-9.-]+\.[a-zA-Z]{2,}'
PHONE_REGEXES = [
    r'(\+?\d{1,3}[\s-]?)?\d{10}',
    r'\(\d{3}\)\s*\d{3}[-.\s]\d{4}',
    r'\d{3}[-.\s]\d{3}[-.\s]\d{4}'
]

SKILLS = [
    "python", "java", "c", "c++", "javascript", "sql", "html", "css",
    "pandas", "numpy", "machine learning", "deep learning", "nlp",
    "flask", "django", "react", "git", "docker", "aws", "matplotlib"
]

# 4. Read PDF Function with File Check
def read_pdf(path):
    if not os.path.exists(path):
        raise FileNotFoundError(f"File not found: {path}")
    if os.path.getsize(path) == 0:
        raise ValueError(f"File is empty: {path}")
    try:
        doc = fitz.open(path)
        text = ""
        for page in doc:
            text += page.get_text("text")
        return text
    except Exception as e:
        raise ValueError(f"Cannot read PDF file: {e}")

# 5. Read DOCX Function with File Check
def read_docx(path):
    if not os.path.exists(path):
        raise FileNotFoundError(f"File not found: {path}")
    if os.path.getsize(path) == 0:
        raise ValueError(f"File is empty: {path}")
    try:
        doc = Document(path)
        return "\n".join([p.text for p in doc.paragraphs])
    except Exception as e:
        raise ValueError(f"Cannot read DOCX file: {e}")

# 6. Preprocess Text
def preprocess_text(text):
    text = text.replace('\r', '\n')
    text = re.sub(r'\n\s*\n', '\n\n', text)
    text = re.sub(r'[ \t]{2,}', ' ', text)
    return text.strip()

# 7. Extract Email
def extract_email(text):
    m = re.search(EMAIL_REGEX, text)
    return m.group(0) if m else None

# 8. Extract Phone
def extract_phone(text):
    found = []
    for pat in PHONE_REGEXES:
        found.extend(re.findall(pat, text))
    phones = []
    for f in found:
        if isinstance(f, tuple):
            phones.append("".join(f))
        else:
            phones.append(f)
    phones = list({re.sub(r'\D', '', p) for p in phones if len(re.sub(r'\D', '', p)) >= 7})
    return phones[0] if phones else None

# 9. Extract Name
def extract_name(text):
    lines = text.splitlines()
    top_text = "\n".join(lines[:8])
    doc_top = nlp(top_text)
    persons = [ent.text.strip() for ent in doc_top.ents if ent.label_ == "PERSON"]
    if persons:
        return persons[0]
    doc_full = nlp(text)
    persons = [ent.text.strip() for ent in doc_full.ents if ent.label_ == "PERSON"]
    return persons[0] if persons else None

# 10. Extract Skills
def extract_skills(text, skills_list=SKILLS):
    text_lower = text.lower()
    found = {s for s in skills_list if s.lower() in text_lower}
    return sorted(found)

# 11. Extract Education
def extract_education(text):
    edu_lines = []
    edu_keywords = [
        "b.tech", "b.e", "bachelor", "m.tech", "m.e", "master",
        "msc", "mba", "ph.d", "phd", "bsc", "mca", "bca"
    ]
    for line in text.splitlines():
        if any(k in line.lower() for k in edu_keywords):
            edu_lines.append(line.strip())
    return edu_lines

# 12. Extract Experience
def extract_experience(text):
    lowered = text.lower()
    if "experience" in lowered:
        parts = re.split(r'\n+', text)
        start = next((i for i, p in enumerate(parts) if "experience" in p.lower()), None)
        if start is not None:
            block = parts[start + 1:start + 9]
            return "\n".join([b.strip() for b in block if b.strip()])
    ranges = re.findall(r'\b(20\d{2})\s*[-–]\s*(Present|20\d{2})\b', text)
    return ranges[:5] or None

# 13. Parse Resume
def parse_resume(path):
    ext = path.split(".")[-1].lower()
    if ext == "pdf":
        txt = read_pdf(path)
    elif ext == "docx":
        txt = read_docx(path)
    else:
        with open(path, "r", encoding="utf-8", errors="ignore") as f:
            txt = f.read()
    txt = preprocess_text(txt)
    return {
        "Name": extract_name(txt),
        "Email": extract_email(txt),
        "Phone": extract_phone(txt),
        "Skills": extract_skills(txt),
        "Education": extract_education(txt),
        "Experience": extract_experience(txt),
    }

# 14. Run Parser
if __name__ == "__main__":
    import sys, json
    if len(sys.argv) < 2:
        print("Usage: python parser.py <resume_file>")
    else:
        try:
            res = parse_resume(sys.argv[1])
            print(json.dumps(res, indent=2))
        except Exception as e:
            print("Error:", e)
