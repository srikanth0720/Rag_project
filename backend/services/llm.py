from groq import Groq, GroqError
from config import GROQ_API_KEY, GROQ_MODEL

SYSTEM_PROMPT = (
    "You answer questions using only the document excerpts provided by the user. "
    "If the excerpts do not contain the answer, say you could not find it in the uploaded documents. "
    "Do not use outside knowledge. Write in plain text without markdown symbols such as ** or #. "
    "Keep the answer clear and short."
)

_client = None


def llm_is_configured():
    return bool(GROQ_API_KEY)


def get_client():
    global _client
    if _client is None:
        _client = Groq(api_key=GROQ_API_KEY, timeout=30.0, max_retries=1)
    return _client


def generate_answer(question, passages):
    """Ask Groq to answer the question from the retrieved passages.

    Returns the answer text, or raises GroqError / ValueError if it fails.
    """
    context = "\n\n".join(f"[Excerpt {i}]\n{text}" for i, text in enumerate(passages, start=1))
    user_message = f"Document excerpts:\n\n{context}\n\nQuestion: {question}"

    response = get_client().chat.completions.create(
        model=GROQ_MODEL,
        messages=[
            {"role": "system", "content": SYSTEM_PROMPT},
            {"role": "user", "content": user_message},
        ],
        temperature=0.2,
        max_completion_tokens=1500,  # reasoning models spend part of this on thinking
    )

    answer = (response.choices[0].message.content or "").strip()
    if not answer:
        raise ValueError("The model returned an empty answer.")
    return answer