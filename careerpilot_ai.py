"""
CareerPilot AI - console career assistant.

Built on your original script and extended with:
  - menu-driven interface (functions instead of one long script)
  - input validation and skill cleaning (spaces, capital letters, synonyms)
  - 5 job roles with skill match score and readiness status
  - full learning plan for every skill
  - role recommendations ranked by match percentage
  - resume scanner (reads a .txt resume and finds skills)
  - mock interview with keyword-based scoring
  - saves your profile (profile.json) and a text report

Run:  python careerpilot_ai.py
"""
import json
import os
import re
from datetime import datetime

PROFILE_FILE = "profile.json"

# ----------------------------------------------------------------------
# Data
# ----------------------------------------------------------------------
JOB_ROLES = {
    "Data Analyst": ["python", "sql", "excel", "power bi", "statistics"],
    "Data Scientist": ["python", "sql", "machine learning", "statistics", "data visualization"],
    "GenAI Engineer": ["python", "llm", "rag", "prompt engineering", "vector databases"],
    "Python Developer": ["python", "oops", "sql", "git", "apis"],
    "Machine Learning Engineer": ["python", "machine learning", "deep learning", "mlops"],
}

# Different ways users may write the same skill -> one standard name
SYNONYMS = {
    "ml": "machine learning",
    "dl": "deep learning",
    "genai": "llm",
    "gen ai": "llm",
    "generative ai": "llm",
    "oop": "oops",
    "oops concepts": "oops",
    "powerbi": "power bi",
    "power-bi": "power bi",
    "vector db": "vector databases",
    "vector database": "vector databases",
    "prompting": "prompt engineering",
    "retrieval augmented generation": "rag",
    "api": "apis",
    "github": "git",
    "visualization": "data visualization",
    "stats": "statistics",
}

LEARNING_PLAN = {
    "python": ["Learn Python fundamentals", "Practise functions and OOP", "Learn Python libraries (NumPy, Pandas)"],
    "sql": ["Learn SQL queries", "Practise Joins and Subqueries", "Learn SQL data analysis"],
    "excel": ["Learn formulas and pivot tables", "Practise data cleaning in Excel", "Build a sales dashboard"],
    "power bi": ["Learn Power BI basics", "Practise DAX measures", "Build an interactive dashboard"],
    "statistics": ["Learn mean, median, variance", "Understand probability and distributions", "Practise hypothesis testing"],
    "data visualization": ["Learn Matplotlib and Seaborn", "Practise Plotly charts", "Build a data story project"],
    "machine learning": ["Understand Machine Learning basics", "Learn Supervised and Unsupervised Learning", "Practise using Scikit-learn"],
    "deep learning": ["Learn neural network basics", "Practise with PyTorch or TensorFlow", "Build an image or text classifier"],
    "llm": ["Understand Large Language Models", "Learn Prompt Engineering", "Practise using LLM APIs"],
    "rag": ["Understand RAG architecture", "Learn Embeddings", "Practise using Vector Databases"],
    "prompt engineering": ["Learn zero-shot and few-shot prompting", "Practise structured outputs (JSON)", "Build a prompt test set"],
    "vector databases": ["Understand embeddings and similarity search", "Practise with FAISS or Chroma", "Build a document search app"],
    "oops": ["Learn classes and objects", "Understand inheritance and polymorphism", "Build a small OOP project"],
    "git": ["Learn commit, branch and merge", "Practise pull requests on GitHub", "Write a clear README"],
    "apis": ["Learn REST basics", "Practise the requests library", "Build an API with FastAPI"],
    "mlops": ["Learn experiment tracking (MLflow)", "Practise Docker for ML", "Learn CI/CD and model deployment"],
}

INTERVIEW_QUESTIONS = {
    "GenAI Engineer": [
        ("What is RAG and why is it useful?", ["retrieval", "embeddings", "vector", "hallucination", "context"]),
        ("How do you reduce hallucinations in an LLM app?", ["rag", "prompt", "grounding", "evaluation", "temperature"]),
        ("What are embeddings?", ["vector", "similarity", "semantic", "numbers", "meaning"]),
    ],
    "Data Scientist": [
        ("Explain overfitting and how to prevent it.", ["training", "validation", "regularization", "cross", "data"]),
        ("What is the difference between supervised and unsupervised learning?", ["labels", "clustering", "classification", "regression"]),
        ("How do you handle missing values?", ["mean", "median", "drop", "impute", "analysis"]),
    ],
    "Data Analyst": [
        ("What is the difference between INNER JOIN and LEFT JOIN?", ["matching", "all rows", "null", "table"]),
        ("How do you clean a messy dataset?", ["missing", "duplicates", "outliers", "format", "validate"]),
        ("What makes a good dashboard?", ["clear", "kpi", "audience", "filters", "simple"]),
    ],
    "Python Developer": [
        ("What is the difference between a list and a tuple?", ["mutable", "immutable", "ordered", "faster"]),
        ("Explain OOP concepts in Python.", ["class", "object", "inheritance", "polymorphism", "encapsulation"]),
        ("What are decorators?", ["function", "wrap", "modify", "behavior"]),
    ],
    "Machine Learning Engineer": [
        ("How do you deploy a model to production?", ["api", "docker", "monitoring", "versioning", "pipeline"]),
        ("What metrics do you use for classification?", ["accuracy", "precision", "recall", "f1", "confusion"]),
        ("What is data drift?", ["distribution", "change", "monitor", "retrain"]),
    ],
}

GENERAL_QUESTIONS = [
    ("Tell me about yourself.", ["skills", "education", "project", "goal"]),
    ("Why do you want this job?", ["learn", "interest", "skills", "company", "growth"]),
    ("Describe a project you built.", ["problem", "solution", "tools", "result"]),
]


# ----------------------------------------------------------------------
# Helpers
# ----------------------------------------------------------------------
def ask(prompt, required=True):
    """input() that does not accept an empty answer (unless required=False)."""
    while True:
        value = input(prompt).strip()
        if value or not required:
            return value
        print("This field cannot be empty, please try again.")


def normalize(skill):
    skill = skill.strip().lower()
    return SYNONYMS.get(skill, skill)


PRETTY = {"llm": "LLM", "rag": "RAG", "sql": "SQL", "apis": "APIs", "mlops": "MLOps",
          "oops": "OOPs", "power bi": "Power BI", "generative ai": "Generative AI"}


def pretty(skill):
    """Nice display name: 'sql' -> 'SQL', 'machine learning' -> 'Machine Learning'."""
    return PRETTY.get(skill.lower(), skill.title())


def parse_skills(text):
    """'Python, SQL , ML' -> ['python', 'sql', 'machine learning'] (no duplicates)."""
    result = []
    for item in text.split(","):
        skill = normalize(item)
        if skill and skill not in result:
            result.append(skill)
    return result


def show_list(title, items):
    print(f"\n==== {title} ====")
    if not items:
        print("(none)")
    for item in items:
        print("-", pretty(item) if isinstance(item, str) else item)


def choose_role():
    roles = list(JOB_ROLES)
    print("\n==== Available Job Roles ====")
    for number, role in enumerate(roles, 1):
        print(f"{number}. {role}")
    while True:
        choice = input("Enter role name or number: ").strip().lower()
        if choice.isdigit() and 1 <= int(choice) <= len(roles):
            return roles[int(choice) - 1]
        for role in roles:
            if role.lower() == choice:
                return role
        print("Invalid choice, try again.")


def find_role_from_goal(goal):
    for role in JOB_ROLES:
        if role.lower() == normalize(goal) or role.lower() == goal.lower():
            return role
    return None


def save_profile(profile):
    with open(PROFILE_FILE, "w", encoding="utf-8") as file:
        json.dump(profile, file, indent=2)


def load_profile():
    if os.path.exists(PROFILE_FILE):
        try:
            with open(PROFILE_FILE, encoding="utf-8") as file:
                return json.load(file)
        except (json.JSONDecodeError, OSError):
            print("Saved profile could not be read. Please create a new one.")
    return None


# ----------------------------------------------------------------------
# Features
# ----------------------------------------------------------------------
def create_profile():
    print("\n==== Create Your Career Profile ====")
    profile = {
        "name": ask("Enter your name: "),
        "qualification": ask("Enter your qualification: "),
        "career_goal": ask("Enter your career goal: "),
        "skills": parse_skills(ask("Enter your skills (comma separated): ", required=False)),
        "experience": ask("Enter your experience (type 'fresher' if none): "),
        "location": ask("Enter your preferred job location: "),
    }
    save_profile(profile)
    print("\n==== Profile Created Successfully! ====")
    return profile


def show_profile(profile):
    print("\n==== Your Career Profile ====")
    print("Name:", profile["name"])
    print("Qualification:", profile["qualification"])
    print("Career Goal:", profile["career_goal"])
    print("Skills:", ", ".join(profile["skills"]) or "(none)")
    print("Experience:", profile["experience"])
    print("Preferred Location:", profile["location"])


def career_guidance(profile):
    print(f"\nHello {profile['name']}! Your AI career assistant is ready.")

    if profile["experience"].lower().startswith(("fresher", "0", "no", "none")):
        print("You are a fresher. Let's prepare you for your first IT job!")
    else:
        print("You have work experience. Let's improve your career opportunities!")

    role = find_role_from_goal(profile["career_goal"])
    if role:
        print(f"Great! Let's prepare you for a {role} role.")
    else:
        print("Let's explore suitable career opportunities for you.")

    skills = profile["skills"]
    if "python" in skills:
        print("Python skill detected! You can start learning Machine Learning.")
    else:
        print("Start learning Python fundamentals first.")

    if "sql" in skills:
        print("SQL skill detected! You can practise database management.")
    else:
        print("Start learning SQL fundamentals.")

    if "machine learning" in skills:
        print("Machine Learning skill: Available")
    else:
        print("Machine Learning skill: Not available")
        print("Recommendation: Start learning Machine Learning")

    recommended = [s for s in ["Machine Learning", "Deep Learning", "Generative AI"]
                   if normalize(s) not in skills]
    show_list("Recommended Skills", recommended)
    return role


def compare_with_role(skills, role):
    required = JOB_ROLES[role]
    available = [s for s in required if s in skills]
    missing = [s for s in required if s not in skills]
    percent = round(len(available) / len(required) * 100, 2)
    return available, missing, percent


def readiness_status(percent):
    if percent >= 70:
        return "You are well prepared for this job."
    if percent >= 40:
        return "Improve your missing skills."
    return "Keep learning! Develop more skills."


def skill_analysis(profile, role):
    skills = profile["skills"]
    available, missing, percent = compare_with_role(skills, role)

    print(f"\n==== Skill Analysis for {role} ====")
    print("Total number of skills you have:", len(skills))
    print("Required skills:", ", ".join(JOB_ROLES[role]))

    print("\n==== Job Skill Comparison ====")
    for skill in JOB_ROLES[role]:
        print(f"{pretty(skill):<22} - {'Available' if skill in skills else 'Missing'}")

    print("\n==== Skill Summary ====")
    print("Available Skills:", len(available))
    print("Missing Skills:", len(missing))

    print("\n==== Career Match Score ====")
    bar = "#" * int(percent // 10) + "-" * (10 - int(percent // 10))
    print(f"Your Skill Match: {percent}%  [{bar}]")
    print("\n==== Career Readiness Status ====")
    print(readiness_status(percent))

    show_list("Skill Recommendations (Learn)", missing)
    return missing


def learning_plan(missing):
    print("\n==== Your Personalized Learning Plan ====")
    if not missing:
        print("No missing skills. Start building projects and applying for jobs!")
        return
    for week, skill in enumerate(missing, 1):
        print(f"\nWeek {week} - Learn: {skill.upper()}")
        steps = LEARNING_PLAN.get(skill, [f"Search beginner tutorials for {skill}",
                                          f"Practise {skill} with a small project"])
        for task in steps:
            print("-", task)


def recommend_job_roles(skills):
    print("\n==== Recommended Job Roles ====")
    results = []
    for role, required in JOB_ROLES.items():
        matched = [s for s in required if s in skills]
        if len(matched) >= 2:
            results.append((round(len(matched) / len(required) * 100), role, matched))
    if not results:
        print("No role matches yet. Learn Python and SQL first!")
        return
    for percent, role, matched in sorted(results, reverse=True):
        print(f"{role} ({percent}% match)")
        print("   Matching skills:", ", ".join(matched))


def analyze_resume(profile, role):
    """Scan a .txt resume for known skills and compare with the target role."""
    print("\n==== Resume Analysis ====")
    path = input("Enter path of your resume .txt file (or press Enter to type skills): ").strip()

    if path:
        try:
            with open(path, encoding="utf-8", errors="ignore") as file:
                text = file.read().lower()
        except OSError:
            print("File not found or cannot be opened.")
            return
        terms = set(LEARNING_PLAN) | set(SYNONYMS)
        resume_skills = sorted({normalize(t) for t in terms
                                if re.search(r"\b" + re.escape(t) + r"\b", text)})
        print("Skills found in resume:", ", ".join(resume_skills) or "(none)")
    else:
        resume_skills = parse_skills(ask("Enter required job skills: "))

    required = JOB_ROLES[role]
    missing_in_resume = [s for s in required if s not in resume_skills]
    not_in_profile = [s for s in resume_skills if s not in profile["skills"]]

    if missing_in_resume:
        print(f"Missing from resume for {role}:", ", ".join(missing_in_resume))
        print("Tip: add these skills with a project example if you know them.")
    else:
        print("Your resume covers all the required skills!")
    if not_in_profile:
        print("Skills in resume but not in your profile:", ", ".join(not_in_profile))


def mock_interview(role):
    questions = INTERVIEW_QUESTIONS.get(role, GENERAL_QUESTIONS)
    print(f"\n==== Mock Interview: {role} ====")
    print("Answer in a few sentences. Scoring is based on key concepts you mention.")
    total = 0
    for number, (question, keywords) in enumerate(questions, 1):
        print(f"\nQ{number}. {question}")
        answer = input("Your answer: ").lower()
        hits = [k for k in keywords if k in answer]
        score = round(len(hits) / len(keywords) * 10, 1)
        total += score
        print(f"Score: {score}/10")
        missed = [k for k in keywords if k not in hits]
        if missed:
            print("Try to mention:", ", ".join(missed))
    average = round(total / len(questions), 1)
    print(f"\nFinal interview score: {average}/10")
    print("Excellent!" if average >= 7 else "Good effort, keep practising!" if average >= 4
          else "Review the basics and try again.")


def save_report(profile, role):
    available, missing, percent = compare_with_role(profile["skills"], role)
    filename = f"careerpilot_report_{profile['name'].replace(' ', '_')}.txt"
    lines = [
        "CAREERPILOT AI REPORT",
        f"Generated: {datetime.now():%Y-%m-%d %H:%M}",
        "",
        f"Name: {profile['name']}",
        f"Qualification: {profile['qualification']}",
        f"Experience: {profile['experience']}",
        f"Preferred location: {profile['location']}",
        f"Skills: {', '.join(profile['skills']) or '(none)'}",
        "",
        f"Target role: {role}",
        f"Match score: {percent}%",
        f"Available skills: {', '.join(available) or '(none)'}",
        f"Missing skills: {', '.join(missing) or '(none)'}",
        f"Status: {readiness_status(percent)}",
        "",
        "Learning plan:",
    ]
    for skill in missing:
        lines.append(f"  {skill.upper()}")
        for task in LEARNING_PLAN.get(skill, ["Search beginner tutorials"]):
            lines.append(f"    - {task}")
    with open(filename, "w", encoding="utf-8") as file:
        file.write("\n".join(lines))
    print(f"\nReport saved as {filename}")


# ----------------------------------------------------------------------
# Main menu
# ----------------------------------------------------------------------
MENU = """
==== CareerPilot AI Menu ====
1. Create / update profile
2. View profile and career guidance
3. Skill analysis and match score
4. Recommended job roles
5. Learning plan
6. Resume analysis
7. Mock interview
8. Change target role
9. Save report
0. Exit"""


def main():
    print("\n==== Welcome to CareerPilot AI ====")
    profile = load_profile()
    if profile:
        print(f"Welcome back, {profile['name']}!")
    role = find_role_from_goal(profile["career_goal"]) if profile else None

    while True:
        print(MENU)
        choice = input("Choose an option: ").strip()

        if choice == "0":
            print("\nThank you for using CareerPilot AI. Your career journey starts here!")
            break
        if choice == "1":
            profile = create_profile()
            role = find_role_from_goal(profile["career_goal"]) or role
            continue
        if profile is None:
            print("Please create your profile first (option 1).")
            continue

        # options below need a target role
        if choice in {"3", "5", "6", "7", "9"} and role is None:
            print("Choose your target job role first.")
            role = choose_role()

        if choice == "2":
            show_profile(profile)
            career_guidance(profile)
        elif choice == "3":
            skill_analysis(profile, role)
        elif choice == "4":
            recommend_job_roles(profile["skills"])
        elif choice == "5":
            _, missing, _ = compare_with_role(profile["skills"], role)
            learning_plan(missing)
        elif choice == "6":
            analyze_resume(profile, role)
        elif choice == "7":
            mock_interview(role)
        elif choice == "8":
            role = choose_role()
            print("Target role set to:", role)
        elif choice == "9":
            save_report(profile, role)
        else:
            print("Invalid option, please choose from the menu.")


if __name__ == "__main__":
    main()