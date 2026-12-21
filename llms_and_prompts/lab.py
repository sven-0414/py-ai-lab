from pydoc import text

import ollama

MODEL = "llama3.2"

r = ollama.chat(
    model=MODEL,
    messages=[
        {
            "role": "user",
            "content": "Explain what a large language model is in two sentences.",
        }
    ],
)

print(r.message.content)

# Exercise 3
words = len(r.message.content.split())

print("Prompt tokens:", r.prompt_eval_count)
print("Answer tokens:", r.eval_count)
print("Words in answer:", words)
print("Tokens per word:", round(r.eval_count / words, 2))

# Prompt tokens: 37
# Answer tokens: 75
# Words in answer: 64
# Tokens per word: 1.17

# Exercise 4

def ask(prompt, temperature=0.7):
    """Send a prompt to the model and return only the answer text."""
    response = ollama.chat(
        model=MODEL,
        messages=[{"role": "user", "content": prompt}],
        options={"temperature": temperature},
    )
    return response.message.content


print(ask("Say hello in three languages."))
