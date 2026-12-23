from pathlib import Path
import ollama

MODEL = "llama3.2"
DATA = Path(__file__).parent  # the folder this .py file is in


def ask(prompt, system=None, temperature=0.7):
    """Send one prompt to the model and return the answer as text."""
    messages = []
    if system:
        messages.append({"role": "system", "content": system})
    messages.append({"role": "user", "content": prompt})
    response = ollama.chat(
        model=MODEL, messages=messages, options={"temperature": temperature}
    )
    return response.message.content


# Exercise 1
text = (DATA / "data" / "customer_messages.txt").read_text(encoding="utf-8")
messages = [m.strip() for m in text.split("---") if m.strip()]


def summarise(message):
    """Put one customer message into a fixed prompt and ask for a summary."""
    prompt = f"""Summarise the customer message between the ### markers in one sentence.
    Write only the summary, nothing else. 

###
{message}
###"""
    return ask(prompt, temperature=0)


for number, message in enumerate(messages, start=1):
    print(number, summarise(message))
