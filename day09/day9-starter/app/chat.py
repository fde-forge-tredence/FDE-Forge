"""Day 9: the AI Assistant chat window (Chainlit).

Run from the repo folder:   python -m chainlit run app/chat.py
Then open http://localhost:8000 . No key needed: it uses saved replies (replay).
Each "P" or "F" block below is one step on the Day 9 page.
"""
import sys
from pathlib import Path

import chainlit as cl

sys.path.insert(0, str(Path(__file__).resolve().parent.parent))  # so "app" imports

from app.chat_logic import answer_question, provider, starter_questions, stream_words  # noqa: E402,F401
from app.feedback import log_feedback  # noqa: E402,F401


# ---- P7 (Challenge C): 4 starter questions as buttons ----


# ---- P8 (Challenge C): each chat keeps its own history ----


# ---- P9 (Challenge C): answer, streamed word by word ----
@cl.on_message
async def on_message(message: cl.Message):
    await cl.Message(content="P9 is not built yet. You typed: " + message.content).send()


# ---- F4 and F5 (Challenge 1): thumbs buttons, and a click writes one line to results/feedback.jsonl ----
