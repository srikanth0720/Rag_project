from groq import GroqError
from services.llm import generate_answer, llm_is_configured
from services.vector_store import search_chunks


def passages_only_answer(passages):
    """Fallback used when no LLM key is set or the LLM call fails."""
    context = "\n\n".join(passages)
    return (
        "I found these relevant passages in your uploaded documents:\n\n"
        + context
        + "\n\n(These are retrieved passages, not a generated summary.)"
    )


def answer_question(db, user_id, question):
    """Find the relevant passages, then let the LLM write the answer from them."""
    matches = search_chunks(db, user_id, question)

    if not matches:
        return {"answer": "", "sources": []}

    passages = [item["text"] for item in matches]
    sources = []
    for item in matches:
        if item["source"] not in sources:
            sources.append(item["source"])

    if not llm_is_configured():
        return {"answer": passages_only_answer(passages), "sources": sources}

    try:
        answer = generate_answer(question, passages)
    except (GroqError, ValueError) as error:
        print(f"Groq request failed: {error}")  # shown in the backend terminal
        answer = passages_only_answer(passages) + "\n\n(The AI answer is unavailable right now.)"

    return {"answer": answer, "sources": sources}