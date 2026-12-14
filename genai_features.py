import re
import time

DEFAULT_MODELS = {
    "Anthropic": "claude-sonnet-4-6",
    "Gemini": "gemini-3.5-flash-lite",
    "OpenAI": "gpt-4o-mini",
}

GEMINI_BASE_URL = "https://generativelanguage.googleapis.com/v1beta/openai/"


class LLMError(RuntimeError):
    def __init__(self, message, status=None):
        super().__init__(message)
        self.status = status


class LLMClient:
    def __init__(self, provider, api_key, model=None):
        if provider not in DEFAULT_MODELS:
            raise ValueError(f"Unknown provider: {provider}")
        self.provider = provider
        self.api_key = api_key
        self.model = model or DEFAULT_MODELS[provider]

    def _ask_once(self, prompt, system="", max_tokens=1000):
        try:
            if self.provider == "Anthropic":
                import anthropic
                client = anthropic.Anthropic(api_key=self.api_key)
                reply = client.messages.create(
                    model=self.model,
                    max_tokens=max_tokens,
                    system=system,
                    messages=[{"role": "user", "content": prompt}],
                )
                return reply.content[0].text

            from openai import OpenAI
            if self.provider == "Gemini":
                client = OpenAI(api_key=self.api_key, base_url=GEMINI_BASE_URL)
            else:
                client = OpenAI(api_key=self.api_key)

            messages = []
            if system:
                messages.append({"role": "system", "content": system})
            messages.append({"role": "user", "content": prompt})

            reply = client.chat.completions.create(
                model=self.model,
                max_tokens=max_tokens,
                messages=messages,
            )
            text = reply.choices[0].message.content
            if not text:
                raise LLMError(
                    f"{self.provider} returned an empty reply "
                    f"(try a larger max_tokens)"
                )
            return text
        except LLMError:
            raise
        except Exception as error:
            status = getattr(error, "status_code", None)
            body = getattr(error, "body", None)
            raise LLMError(
                f"{self.provider} request failed (model={self.model}, "
                f"status={status}): {error} | {body}",
                status=status,
            ) from error

    def ask(self, prompt, system="", max_tokens=1000, retries=3):
        last_error = None
        for attempt in range(retries):
            try:
                return self._ask_once(prompt, system=system, max_tokens=max_tokens)
            except LLMError as error:
                last_error = error
                # Wrong model, bad key or bad request: retrying won't help
                if error.status in (400, 401, 403, 404):
                    raise
                time.sleep(2 ** attempt)
        raise last_error


class Retriever:
    """Simple keyword-based search over a list of text documents."""

    def __init__(self, documents=None):
        self.documents = list(documents or [])
        self.backend = "keyword"

    def add(self, text):
        self.documents.append(text)

    @staticmethod
    def _words(text):
        return set(re.findall(r"[a-z0-9]+", text.lower()))

    def search(self, query, top_k=3):
        query_words = self._words(query)
        scored = []
        for doc in self.documents:
            score = len(query_words & self._words(doc))
            if score > 0:
                scored.append((score, doc))
        scored.sort(key=lambda item: item[0], reverse=True)
        return [doc for _, doc in scored[:top_k]]


def build_roadmap(client, retriever, goal, skills, weeks=8):
    """Return (roadmap_text, retrieved_docs)."""
    query = f"{goal} " + " ".join(skills)
    docs = retriever.search(query) if retriever is not None else []
    context = "\n".join(f"- {doc}" for doc in docs)

    if client is None:
        steps = [
            "Python and data handling basics",
            "APIs and prompt engineering",
            "Embeddings and vector search (RAG)",
            "Building a small LLM app",
            "Evaluation, testing and deployment",
            "Portfolio project and write-up",
        ]
        lines = [f"Roadmap to become a {goal} ({weeks} weeks):"]
        for number, step in enumerate(steps, start=1):
            lines.append(f"{number}. {step}")
        return "\n".join(lines), docs

    system = "You are a career coach for aspiring AI engineers."
    prompt = (
        f"Create a {weeks}-week roadmap to become a {goal}.\n"
        f"Skills the user already has or wants to focus on: {', '.join(skills)}\n"
        f"Extra context:\n{context or 'None'}\n"
        "Give a week-by-week plan with one small project per phase."
    )
    text = client.ask(prompt, system=system, max_tokens=1500)
    return text, docs


def evaluate_answer_ai(client, question, answer, keywords=None):
    """Return (score_out_of_10, feedback) using the LLM."""
    system = (
        "You are a strict senior interviewer for AI engineer roles. "
        "Give 9-10 only for answers that are accurate, complete and include "
        "a concrete example. Short or generic answers should get 5-7. "
        "Always say what is missing."
    )
   
    prompt = (
        f"Interview question: {question}\n"
        f"Candidate answer: {answer}\n"
        f"Good answers may mention: {', '.join(keywords or [])}\n"
        "Reply in exactly this format:\n"
        "SCORE: <number from 0 to 10>\n"
        "FEEDBACK: <2 short sentences on what to improve>"
    )
    text = client.ask(prompt, system=system, max_tokens=800)
    match = re.search(r"SCORE:\s*(\d+(?:\.\d+)?)", text)
    score = min(float(match.group(1)), 10) if match else 0.0
    feedback = text.split("FEEDBACK:", 1)[-1].strip()
    return score, feedback

import os


def load_knowledge(path="knowledge.txt"):
    """Read knowledge.txt and return a list of notes (one per line)."""
    full_path = os.path.join(os.path.dirname(os.path.abspath(__file__)), path)
    if not os.path.exists(full_path):
        return []
    with open(full_path, encoding="utf-8") as f:
        return [line.strip() for line in f if line.strip()]

import math

EMBEDDING_MODELS = ["gemini-embedding-001", "text-embedding-004"]


class SmartRetriever(Retriever):
    """Meaning-based search with Gemini embeddings (falls back to keywords)."""

    def __init__(self, documents=None, api_key=None):
        super().__init__(documents)
        self.api_key = api_key
        self.vectors = []
        self.embed_model = None
        self.error = None
        if api_key and self.documents:
            self._build_index()

    def _embed(self, texts):
        from openai import OpenAI
        client = OpenAI(api_key=self.api_key, base_url=GEMINI_BASE_URL)
        models = [self.embed_model] if self.embed_model else EMBEDDING_MODELS
        last_error = None
        for model in models:
            try:
                reply = client.embeddings.create(model=model, input=texts)
                self.embed_model = model
                return [item.embedding for item in reply.data]
            except Exception as error:
                last_error = error
        raise last_error

    def _build_index(self):
        try:
            self.vectors = self._embed(self.documents)
            self.backend = f"embeddings ({self.embed_model})"
        except Exception as error:
            self.error = str(error)
            self.vectors = []
            self.backend = "keyword"

    def add(self, text):
        super().add(text)
        if self.vectors:
            try:
                self.vectors.append(self._embed([text])[0])
            except Exception:
                self.vectors = []
                self.backend = "keyword"

    @staticmethod
    def _cosine(a, b):
        dot = sum(x * y for x, y in zip(a, b))
        norm_a = math.sqrt(sum(x * x for x in a))
        norm_b = math.sqrt(sum(y * y for y in b))
        return dot / (norm_a * norm_b) if norm_a and norm_b else 0.0

    def search(self, query, top_k=3):
        if not self.vectors:
            return super().search(query, top_k)
        try:
            query_vector = self._embed([query])[0]
        except Exception:
            return super().search(query, top_k)
        scored = [
            (self._cosine(query_vector, vector), doc)
            for vector, doc in zip(self.vectors, self.documents)
        ]
        scored.sort(key=lambda item: item[0], reverse=True)
        return [doc for _, doc in scored[:top_k]]



# ---------- Evaluation ----------

RETRIEVAL_TESTS = [
    {"role": "Data Analyst", "skills": ["SQL", "Excel", "Power BI"], "expected": "Data Analyst:"},
    {"role": "Data Scientist", "skills": ["Python", "Statistics", "Machine Learning"], "expected": "Data Scientist:"},
    {"role": "GenAI Engineer", "skills": ["LLM", "RAG", "Embeddings"], "expected": "GenAI Engineer:"},
    {"role": "Python Developer", "skills": ["Python", "Git", "APIs"], "expected": "Python Developer:"},
    {"role": "Machine Learning Engineer", "skills": ["Python", "Docker", "Deployment"], "expected": "Machine Learning Engineer:"},
]


def evaluate_retrieval(retriever, tests=None, top_k=3):
    """Check that the right note is found for each role. Returns (rows, percent)."""
    tests = tests or RETRIEVAL_TESTS
    rows = []
    hits = 0
    for test in tests:
        query = f"{test['role']} " + " ".join(test["skills"])
        docs = retriever.search(query, top_k=top_k)
        found = any(test["expected"].lower() in doc.lower() for doc in docs)
        hits += 1 if found else 0
        rows.append({
            "Role": test["role"],
            "Expected note": test["expected"],
            "Found": "Yes" if found else "No",
        })
    percent = round(100 * hits / len(tests))
    return rows, percent


def judge_roadmap(client, role, roadmap, docs):
    """Ask the LLM to score a roadmap. Returns (score_out_of_10, feedback)."""
    system = (
        "You are a very strict reviewer of career roadmaps. Start from 5/10. "
        "Add points only for: week-by-week plan (+1), one project per phase (+1), "
        "tailored to the target role (+1.5), uses the given sources (+1.5). "
        "If the sources do not match the target role, subtract 2. "
        "Never give more than 8 unless everything is excellent. "
        "Always name at least one weakness."
    )
    sources = "\n".join(f"- {doc}" for doc in docs) or "None"
    prompt = (
        f"Target role: {role}\n"
        f"Sources the roadmap should use:\n{sources}\n\n"
        f"Roadmap:\n{roadmap[:6000]}\n\n"
        "Reply in exactly this format:\n"
        "SCORE: <number from 0 to 10>\n"
        "FEEDBACK: <2 short sentences on what to improve>"
    )
    text = client.ask(prompt, system=system, max_tokens=800)
    match = re.search(r"SCORE:\s*(\d+(?:\.\d+)?)", text)
    score = min(float(match.group(1)), 10) if match else 0.0
    feedback = text.split("FEEDBACK:", 1)[-1].strip()
    return score, feedback