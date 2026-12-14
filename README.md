# CareerPilot AI

An AI career assistant built with Python, Streamlit and Gemini.

## Features
- Profile form and dashboard
- AI mock interview with scores and feedback
- AI roadmap generator using RAG (embeddings + knowledge notes)
- Sources shown for every roadmap
- Evaluation: retrieval accuracy test and LLM roadmap judge

## Tech
Python, Streamlit, Gemini API, embeddings, RAG

## How to run
1. `pip install -r requirements.txt`
2. Set your key: `setx GEMINI_API_KEY "your-key"` and reopen the terminal
3. `python -m streamlit run careerpilot_web.py`

## Evaluation results
- Retrieval accuracy: 100% on 5 roles
- Roadmap quality score (LLM judge): 7.5/10