import re
from datetime import date
from pathlib import Path

import ollama

# MODEL = "llama3.2"
MODEL = "qwen2.5:14b"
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
# print("Number of messages:", len(messages))
# print()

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

    # print("Message:", message)
    # print("Zero-shot:", ask(zero_prompt, temperature=0))
    # print("Few-shot: ", ask(few_prompt, system=FEW_SHOT_SYSTEM, temperature=0))
    # print()


# Exercise 6
membership_file = DATA / "data" / "membership.txt"
membership = membership_file.read_text(encoding="utf-8")

facts = f"""Use only the information between the ### markers.

###
{prices}

{membership}
###

"""

question = "A member rents 2 e-bikes for 4 days. What is the total price?"

# print("Only the number:")
# print(ask(facts + question + " Answer with only the number.", temperature=0))

# print()
# print("Step by step:")
# print(ask(facts + question + " Calculate step by step.", temperature=0))

# print()
# print("Python:")
# price = 2 * 35 * 4
# price = price * 0.85
# price = price * 0.90
# print(round(price, 2))

# -------------------------------------------------------------------------
# Extra Tessting
# import json

# question = "A member rents 2 e-bikes for 4 days. What is the total price?"

# # 1. The model reads the numbers from the question
# extract_prompt = f"""Read the customer question and return JSON with these keys:
# "bike_type": one of "city bike", "e-bike", "cargo bike", "kids bike"
# "bikes": number of bikes (integer)
# "days": number of days (integer)
# "member": true or false

# Question: {question}"""

# r = ollama.chat(
#     model=MODEL,
#     messages=[{"role": "user", "content": extract_prompt}],
#     format="json",
#     options={"temperature": 0},
# )
# data = json.loads(r.message.content)
# print("Extracted:", data)

# # 2. Python reads the day prices from the price list text
# day_prices = {}
# for line in prices.splitlines():
#     match = re.match(r"(.+?): (\d+) euro per day", line.strip())
#     if match:
#         day_prices[match.group(1).lower()] = int(match.group(2))

# # 3. Python calculates the price
# total = data["bikes"] * data["days"] * day_prices[data["bike_type"]]
# if data["days"] >= 3:
#     total = total * 0.85
# if data["member"]:
#     total = total * 0.90

# print("Total price:", round(total, 2))

# Exercise 7
# topic = "Explain how e-bike batteries work."

# print("Negative instruction:")
# print(ask(topic + " Don't use technical words."))

# print()
# print("Positive instruction:")
# print(
#     ask(
#         topic + " Use words a 12-year-old understands, "
#         "and compare the battery to something from everyday life."
#     )
# )

# Exercise 8

# PROMPTS = [
#     # Version 1: a simple request
#     "Write a product text about the cargo bike.",
#     # Version 2:
#     "Write a product text about the cargo bike. "
#     "It costs 45 euro per day and fits two children.",
#     # Version 3: exact length
#     "Write a product text about the cargo bike in exactly 3 sentences. "
#     "Mention that it costs 45 euro per day and that it fits two children.",
#     # Version 4: role and audience
#     "You write for Brightline Bikes, a bike rental shop. "
#     "Write a product text about the cargo bike for families. "
#     "Use exactly 3 sentences. Mention that it costs 45 euro per day "
#     "and that it fits two children. "
#     "Answer with only the text, no heading and no introduction.",
# ]


# def check(text):
#     """Check the three requirements and return the result."""
#     sentences = [s for s in re.split(r"[.!?]+", text) if s.strip()]
#     return {
#         "3 sentences": len(sentences) == 3,
#         "price": "45" in text,
#         "two children": "two children" in text.lower(),
#     }


# for number, prompt in enumerate(PROMPTS, start=1):
#     answer = ask(prompt)
#     print(f"Version {number}:")
#     print(answer)
#     print(check(answer))
#     print()

# Exercise 9
# bad_prompt = "help me with an email to a customer"

# policy_file = DATA / "data" / "booking_and_cancellation.txt"
# policy = policy_file.read_text(encoding="utf-8")

# message = (
#     "I want to complain. I was charged 50 euro for cancelling, "
#     "but I cancelled two days before! This is not OK. Peter Novak"
# )

# system_prompt = """You are a friendly support agent for Brightline Bikes, a bike rental shop.
# Write a reply to the customer's message.
# Use only the policy text. If the answer is not there, say that you will ask a colleague.
# Compare the facts of this customer's case with the policy before you answer.
# Never promise a refund. Say that a colleague will check the booking.
# Be friendly and calm, even if the customer is angry. Start with a short apology.
# Format: a subject line, then a plain text email with at most 5 sentences, ending with "Kind regards, Brightline Bikes Support".

# Example answers:

# Subject: Changing your booking
# Hi Anna, thank you for your message. You can change the date of a booking for free once, up to 24 hours before the start. Kind regards, Brightline Bikes Support

# Subject: Group booking
# Hi Tom, thank you for your message. Group bookings for 10 or more bikes must be made at least 7 days ahead. Kind regards, Brightline Bikes Support"""

# user_prompt = f'''Policy:
# """
# {policy}
# """

# Facts about this case:
# The customer cancelled 48 hours before the start of the rental.

# Customer message:
# """
# {message}
# """

# Write a reply to the customer.'''

# print(ask(bad_prompt))
# print()
# print(ask(user_prompt, system=system_prompt))

# I can't get llama3.2 to give me the correct answer, only when I change to qwen2.5:14b the answer is correct.

# Exercise 10
system_prompt = """You are a friendly booking assistant for Brightline Bikes, a bike rental shop.
To make a booking you need three things from the customer:
1. The bike type: city bike, e-bike, cargo bike or kids bike.
2. The number of days.
3. The start day. This can be a weekday or a date, for example "Friday", "from Tuesday" or "24 December".
Read the customer's message carefully. Only ask about things that are really missing.
If one or more of the three things is missing, do not guess. Ask one short question about what is missing.
If you have all three, confirm the booking in one sentence and do not ask any question."""

messages = [
    "I want to rent a bike.",
    "I want to rent a city bike for 2 days from Monday.",
]

for message in messages:
    print("Customer:", message)
    print("Assistant:", ask(message, system=system_prompt, temperature=0))
    print()
