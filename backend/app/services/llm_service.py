import os
from typing import Any

from dotenv import load_dotenv
from groq import Groq

from app.config import ENV_FILE

load_dotenv(ENV_FILE)

client = Groq(
    api_key=os.getenv("GROQ_API_KEY")
)


def _build_messages(message: str, context_chunks: list[dict[str, Any]] | None = None):
    if context_chunks:
        context_text = "\n\n".join(
            f"[Source: {chunk['source']}, chunk {chunk['chunk_number']}"
            f"{', page ' + str(chunk['page_number']) if chunk.get('page_number') else ''}"
            f"]\n{chunk['text']}"
            for chunk in context_chunks
        )

        system_content = (
            "Tu es un assistant utile. Réponds à la question en utilisant "
            "uniquement les informations du contexte documentaire fourni. "
            "Si la réponse n'est pas dans le contexte, dis-le clairement."
        )

        user_content = f"Contexte:\n{context_text}\n\nQuestion: {message}"

    else:
        system_content = "Tu es un assistant utile."
        user_content = message

    return [
        {"role": "system", "content": system_content},
        {"role": "user", "content": user_content},
    ]


def ask_llm(message: str, context_chunks: list[dict[str, Any]] | None = None) -> str:
    response = client.chat.completions.create(
        model="llama-3.1-8b-instant",
        messages=_build_messages(message, context_chunks),
    )

    return response.choices[0].message.content