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
# print("Vague prompt:")
# print(ask("Write about bikes."))

# print()
# print("Specific prompt:")
# print(
#    ask(
#        "Write 3 short tips for a beginner who rents a bike for the first time. "
#        "Use a numbered list with one sentence per tip."
#    )
# )

# Exercise 2
question = "Can I rent a bike for my 10-year-old?"

# print("Without system prompt:")
# print(ask(question))

# print()
# print("With system prompt:")
# print(
#     ask(
#         question,
#         system="You are a friendly support agent for Brightline Bikes, "
#         "a bike rental shop. Answer in at most 2 sentences.",
#     )
# )

# Exercise 3
prices_file = DATA / "data" / "rental_prices.txt"
prices = prices_file.read_text(encoding="utf-8")

prompt = f"""Use only the price list between the ### markers.

###
{prices}
###

How much does an e-bike cost for 3 days?"""

# print(ask(prompt))

# Exercise 4
base = f"""Use only the price list between the ### markers.

###
{prices}
###

"""

# print("a) Bullet list:")
# print(ask(base + "List the four bike types as a bullet list."))

# print()
# print("b) Table:")
# print(ask(base + "Make a Markdown table with the bike type and the price per day."))

# print()
# print("c) Cheapest:")
# print(ask(base + "Which bike type is the cheapest? Answer with one word only."))

# Exercise 5
text = (DATA / "data" / "customer_messages.txt").read_text(encoding="utf-8")
messages = [m.strip() for m in text.split("---") if m.strip()]
print("Number of messages:", len(messages))
print()

CATEGORIES = "booking, repair, complaint, damage, other"

FEW_SHOT_SYSTEM = f"""You classify one customer message for a bike rental shop.
The categories are: {CATEGORIES}.
Reply with only one category word, nothing else.

Examples:
Message: I want to rent a city bike on Saturday.
Category: booking

Message: I dropped the bike and the front wheel is bent.
Category: damage

Message: Do you sell bike helmets?
Category: other"""

for message in messages:
    zero_prompt = (
        f"Classify this customer message as one of: {CATEGORIES}.\n\nMessage: {message}"
    )

    few_prompt = f"Message: {message}\nCategory:"

    print("Message:", message)
    print("Zero-shot:", ask(zero_prompt, temperature=0))
    print("Few-shot: ", ask(few_prompt, system=FEW_SHOT_SYSTEM, temperature=0))
    print()
