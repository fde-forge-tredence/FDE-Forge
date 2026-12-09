"""Day 9: the AI Assistant chat window (Chainlit).

Run from the repo folder:   python -m chainlit run app/chat.py
Then open http://localhost:8000 . No key needed: it uses saved replies (replay).
Day 10: run it on port 8001, because the API uses 8000:  python -m chainlit run app/chat.py --port 8001
"""
import sys
from pathlib import Path

import chainlit as cl

sys.path.insert(0, str(Path(__file__).resolve().parent.parent))  # so "app" imports

from app.chat_logic import answer_question, provider, starter_questions, stream_words  # noqa: E402
from app.feedback import log_feedback  # noqa: E402


# ---- P7 (Guided lab C): 4 starter questions as buttons ----
@cl.set_starters
async def starters():
    return [cl.Starter(label=q, message=q) for q in starter_questions()]


# ---- P8 (Guided lab C): each chat keeps its own history ----
@cl.on_chat_start
async def start():
    cl.user_session.set("history", [])


# ---- P9 (Guided lab C): answer, streamed word by word ----
@cl.on_message
async def on_message(message: cl.Message):
    # U4 (Capstone): get the text from the store API with reply_text(), not from answer_question()
    text, _ = answer_question(message.content, provider())
    history = cl.user_session.get("history")
    history.append({"question": message.content, "answer": text})
    reply = cl.Message(content="")
    for word in stream_words(text):
        await reply.stream_token(word)
    # ---- F4 (Challenge): thumbs buttons under every answer ----
    turn = len(history) - 1
    reply.actions = [
        cl.Action(name="feedback", payload={"turn": turn, "rating": "up"}, label="👍 Helpful"),
        cl.Action(name="feedback", payload={"turn": turn, "rating": "down"}, label="👎 Not helpful"),
    ]
    history[turn]["buttons"] = reply.actions
    await reply.send()


# ---- F5 (Challenge): a click writes one line to results/feedback.jsonl ----
@cl.action_callback("feedback")
async def on_feedback(action: cl.Action):
    turn = cl.user_session.get("history")[action.payload["turn"]]
    log_feedback(turn["question"], turn["answer"], action.payload["rating"])
    for button in turn["buttons"]:  # one rating per answer
        await button.remove()
    await cl.Message(content="Thanks, feedback saved.").send()
