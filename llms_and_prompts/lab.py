import time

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

# Exercise 8
print()
print(ask("How many times does the letter r appear in the word strawberry?"))
print()
# Twice, LOL.

# Exercise 9
# An LLM works by processing input text as a sequence of tokens (words, part of words, or
# characters) through a transformer architecture that uses self-attention mechanisms to
# understand context and relationships between tokens.

# During training, the model learns to predict the next token in a sequence by being fed
# text data, where it essentially learns patterns in language structure and semantics.
# The model's output for any given input is determined by calculating probabilities for
# each possible next token, with the actual token selected based on these probability
# distributions.

# The temperature parameter controls how "sharp" or "soft" these probability
# distributions are - a low temperature makes the model more confident and deterministic
#  in choosing the highest-probability token, while a high temperature introduces more
# randomness and creativity. The training process involves optimizing millions of
# parameters to minimize prediction errors across the entire dataset, allowing the model
#  to generate coherent text that aligns with the statistical patterns it learned during
# training.

# Exercise 10

QUESTIONS = [
    "Explain what a large language model is in two sentences.",
    "How many times does the letter r appear in the word strawberry?",
    "What is 17 times 23?",
]

for model in [MODEL, "llama3.2:1b"]:
    print("Model:", model)
    for question in QUESTIONS:
        start = time.perf_counter()
        r = ollama.chat(model=model, messages=[{"role": "user", "content": question}])
        seconds = time.perf_counter() - start

        print("Q:", question)
        print("A:", r.message.content)
        print(f"Time: {seconds:.2f} s, tokens per second: {r.eval_count / seconds:.1f}")
        print()
