
from config import GEMINI_MODEL


def generate_answer(client, question, retrieved_passages, chat_history):

    context_parts = []

    for index, item in enumerate(retrieved_passages, start=1):

        page = item.get("page")
        page_info = f"Page {page}" if page else "Page unavailable"

        context_parts.append(
            f"[Source {index}: {item['document']} | "
            f"{page_info} | Relevance: {item['score']:.3f}]\n"
            f"{item['text']}"
        )

    context = "\n\n".join(context_parts)

    history = "\n".join(
        f"{item.get('role', 'unknown')}: {item.get('content', '')}"
        for item in chat_history
    )

    prompt = f"""
You are MindVault, a careful AI document assistant.

Answer the current question using ONLY the retrieved document passages.

RULES:
- Never invent facts or citations.
- If the answer is not available in the passages, clearly say so.
- Give clear and simple explanations.
- Use conversation history only to understand follow-up questions.
- Mention the source document name when relevant.
- Mention page numbers only when provided.
- Do not invent page numbers.
- Do not cite sources that do not support your answer.

RECENT CONVERSATION:
{history if history else "(No previous conversation.)"}

RETRIEVED DOCUMENT PASSAGES:
{context}

CURRENT QUESTION:
{question}

Provide a helpful answer based on the retrieved passages.
"""

    response = client.models.generate_content(
        model=GEMINI_MODEL,
        contents=prompt
    )

    return response.text or "Sorry, I could not generate an answer."
