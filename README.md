# CareerPilot_AI ✈️

**Your career takes flight.** CareerPilot_AI is an AI career assistant for job seekers. It finds your skill gaps, writes a week-by-week learning roadmap with sources, searches job vacancies worldwide, and helps you prepare for interviews.

Built with **Python, Streamlit and the Google Gemini API**.

## Features

- 🎯 **Skill match**: compares your skills with a target job role and shows what is available and what is missing
- 🗺️ **AI roadmap with sources (RAG)**: finds notes in a knowledge file, then Gemini writes a personal roadmap from them
- 💼 **Job vacancies**
  - Online (remote) jobs from Remote OK
  - Offline (on-site) job searches for 170+ countries (Naukri, Indeed, LinkedIn, Google Jobs)
  - Skill match for every job, with the skills to learn before applying
  - Filters for freshers, minimum skill match and visa sponsorship
  - A tracker for Saved, Applied, Interview, Rejected and Offer
- 📝 **Resume check** and 🎤 **mock interview** with AI scoring
- 💡 **Interview Tips**, 🔁 **Try Again** (after a failed interview), 🏆 **Career Tips** (after a pass)
- 🌟 **Motivation** quotes from tech leaders and 🎬 **Watch and Win** videos
- ⭐ **My Progress**: rate the website and leave a comment
- 🧪 **Developer evaluation page** (open with `?dev=1`): tests whether the search finds the right notes and uses an AI judge to score the roadmap

## Tech stack

Python · Streamlit · Google Gemini API · RAG (retrieval-augmented generation) · Pillow · Requests

## How it works

1. The user fills in a profile (name, skills, target role).
2. Plain Python compares the user's skills with the role's skills.
3. For the roadmap, the app searches `knowledge.txt` for notes about the role, and Gemini writes the roadmap using only those notes.
4. The developer evaluation page checks the search with test cases and asks an AI judge to score the roadmap.

## Run it on your computer

```bash
git clone https://github.com/ancyofficial2000-hue/CareerPilot-AI.git
cd CareerPilot-AI
pip install -r requirements.txt
```

Set your Gemini API key (get one free at Google AI Studio). On Windows PowerShell:

```powershell
setx GEMINI_API_KEY "your_key_here"
```

Close and reopen your terminal, then run:

```bash
python -m streamlit run careerpilot_web.py
```

**Optional:** to search on-site jobs inside the app with skill match, add free Adzuna keys:

```powershell
setx ADZUNA_APP_ID "your_app_id"
setx ADZUNA_APP_KEY "your_app_key"
```

Never put API keys in your code or upload them to GitHub.

## Project files

| File | What it does |
|---|---|
| `careerpilot_web.py` | The Streamlit website: pages, buttons and layout |
| `careerpilot_ai.py` | Job roles, skills, learning plans and skill-matching logic |
| `genai_features.py` | The AI part: Gemini client, retrieval, roadmap and evaluation |
| `knowledge.txt` | The notes the AI searches for the roadmap |
| `images/` | Logo, banners and photos |

## Credits

- Remote jobs from [Remote OK](https://remoteok.com). On-site jobs by [Adzuna](https://www.adzuna.com).
- Photos of tech leaders are from Wikimedia Commons, with credits shown on the Motivation page.
- Some pictures were created with AI image tools.

## Author

Built by **A. Ancy** as a portfolio project to grow into a GenAI engineer.

LinkedIn: [linkedin.com/in/ancy-datascience](https://www.linkedin.com/in/ancy-datascience)
