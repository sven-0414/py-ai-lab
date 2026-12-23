import json
from pathlib import Path
from typing import Literal

import ollama
from pydantic import BaseModel, Field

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


# def summarise(message):
#     """Put one customer message into a fixed prompt and ask for a summary."""
#     prompt = f"""Summarise the customer message between the ### markers in one sentence.
#     Write only the summary, nothing else.
# ###
# {message}
# ###"""
#     return ask(prompt, temperature=0)


# for number, message in enumerate(messages, start=1):
#     print(number, summarise(message))

# Exercise 2

# EXTRACT_SYSTEM = """Extract information from the customer message.
# Answer with JSON only, using these keys:
# "name": the customer's name, or null if not given
# "bike_type": the type of bike, or null if not given
# "problem": a short description of the problem"""


# def extract(message):
#     """Ask the model for JSON and turn the answer into a dict."""
#     response = ollama.chat(
#         model=MODEL,
#         messages=[
#             {"role": "system", "content": EXTRACT_SYSTEM},
#             {"role": "user", "content": message},
#         ],
#         format="json",
#         options={"temperature": 0},
#     )
#     return json.loads(response.message.content)


# data = extract(messages[0])
# print(data)
# print("Name:", data["name"])
# print("Bike:", data["bike_type"])
# print("Problem:", data["problem"])


# Exercise 3
class Ticket(BaseModel):
    """One support ticket made from a customer message."""

    category: Literal["booking", "repair", "complaint", "damage", "other"]
    urgency: int = Field(ge=1, le=5)
    customer_name: str | None
    summary: str


TICKET_SYSTEM = """Read the customer message and make a support ticket.

category: pick the one that fits best.
  booking: the customer wants to rent, book, change or deliver a bike
  repair: something on the bike is broken or does not work
  complaint: the customer is unhappy about a fee, a price or the service
  damage: the bike is damaged, lost or stolen
  other: anything else

urgency: 1 is not urgent at all, 5 is very urgent.
  Use 4 or 5 when the customer is stuck, stranded or without a bike right now.

customer_name: the name in the message, or null if there is none.
summary: one short sentence. Only write facts from the message."""


def make_ticket(message):
    """Ask the model for a ticket that follows the Ticket schema."""
    response = ollama.chat(
        model=MODEL,
        messages=[
            {"role": "system", "content": TICKET_SYSTEM},
            {"role": "user", "content": message},
        ],
        format=Ticket.model_json_schema(),
        options={"temperature": 0},
    )
    return Ticket.model_validate_json(response.message.content)


tickets = [make_ticket(message) for message in messages]

for number, ticket in enumerate(tickets, start=1):
    print(
        number,
        ticket.category,
        ticket.urgency,
        ticket.customer_name,
        "|",
        ticket.summary,
    )
