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
    """Send a prompt to a model and return the answer."""
    response = ollama.chat(
        model=MODEL,
        messages=[{"role": "user", "content": prompt}],
        options={"temperature": temperature},
    )
    return response.message.content


print(ask("Say hello in three languages."))

# Exercise 5
prompt = "Suggest a name for a bike shop. Answer with the name only."

print("\n\nTemperature 0:")
for _ in range(3):
    print(ask(prompt, temperature=0))

print("Temperature 1.5:")
for _ in range(3):
    print(ask(prompt, temperature=1.5))


# Exercise 6
print()
print(ask("My name is Alex."))
print()
print(ask("What is my name?"))

# No memory between sessions

# Exercise 7

print()
print(ask("What is the newest version of Python?"))
# Python 3.11, which was released on October 25, 2022.
print()
print(ask("What happened yesterday?"))
# I don't have have access to real-time information or a physical presence
