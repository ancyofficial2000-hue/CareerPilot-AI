# CareerPilot_AI 🧭✈️

**Your career takes flight.**

CareerPilot_AI is an AI-powered career guidance web app for freshers who want to start a career in IT. The user picks a target job role, selects the skills they already have, and gets a personal skill match, a learning plan, an AI-generated roadmap, interview practice and a career coach chat.

Built with **Python**, **Streamlit** and **Generative AI (Google Gemini)**.

---

## Screenshots

| Home | Learning plan |
|------|---------------|
| ![Home](screenshots/home.png.png) | ![Learning plan](screenshots/learning_plan.png.png) |

| AI Coach | Interview practice |
|----------|--------------------|
| ![AI Coach](screenshots/ai_coach.png.png) | ![Interview](screenshots/interview.png.png) |

| Job vacancies |
|---------------|
| ![Jobs](screenshots/jobs.png.png) |

---

## Features

**Profile and skills**
- Choose a target job role (Data Analyst, Data Scientist, GenAI Engineer, Python Developer, Machine Learning Engineer)
- Select only the skills that belong to that role
- Career match score and a skill list marked as available or missing

**Learning and planning**
- Learning plan with clear steps for every missing skill
- AI roadmap built from a knowledge base (retrieval augmented generation, RAG)
- Evaluation page where an AI judge scores the generated roadmap

**Practice**
- Resume check and mock interview with AI feedback on each answer
- Interview tips, a "Try Again" page for failed interviews and career tips for passed ones

**Support**
- AI Coach: a chat that answers career questions using the user's role and skills
- Motivation, Watch and Win, Jobs and My Progress pages

---

## Pages

1. Home
2. Roadmap
3. Motivation
4. Watch and Win
5. Interview Tips
6. Try Again
7. Career Tips
8. Jobs
9. AI Coach
10. My Progress

---

## Tech stack

| Area | Tools |
|------|-------|
| Language | Python |
| Web app | Streamlit |
| AI model | Google Gemini (the code also supports Anthropic and OpenAI) |
| AI technique | RAG (retrieval from `knowledge.txt`), AI evaluation |

---

## Project structure

```
CareerPilot_AI/
├── careerpilot_web.py    # Streamlit app (pages and design)
├── careerpilot_ai.py     # Job roles, skills, learning plan, interview questions
├── genai_features.py     # LLM client, RAG retriever, AI evaluation
├── knowledge.txt         # Knowledge base used for the AI roadmap
├── requirements.txt      # Python packages
├── images/               # Logo and page pictures
└── screenshots/          # Screenshots used in this README
```

---

## How to run

**1. Clone the project**

```bash
git clone https://github.com/<your-username>/<your-repo-name>.git
cd <your-repo-name>
```

**2. Install the packages**

```bash
pip install -r requirements.txt
```

**3. Add your Gemini API key**

Create a key in Google AI Studio, then set it as an environment variable.

Windows (PowerShell):

```powershell
setx GEMINI_API_KEY "your-key-here"
```

Close and reopen your terminal (or VS Code) after this step.

**4. Start the app**

```bash
streamlit run careerpilot_web.py
```

Open `http://localhost:8501` in your browser.

> Never put your API key inside the code or upload it to GitHub.

---

## What I learned

- Building a multi-page web app with Streamlit
- Using an LLM through an API, with retries and error handling
- Retrieval augmented generation (RAG) for a more reliable roadmap
- Evaluating AI output with an AI judge
- Designing a clean, consistent user interface

---

## Future ideas

- Resume upload and PDF export of the roadmap
- Live job listings
- Saving user progress in a database
- Deploying the app online

---

## Author

**Ancy**
Aspiring GenAI Engineer · Python · Streamlit · Generative AI

Feel free to open an issue or share feedback. ⭐ the repo if you like it!
