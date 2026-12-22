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
print("Vague prompt:")
print(ask("Write about bikes."))

print()
print("Specific prompt:")
print(
    ask(
        "Write 3 short tips for a beginner who rents a bike for the first time. "
        "Use a numbered list with one sentence per tip."
    )
)
