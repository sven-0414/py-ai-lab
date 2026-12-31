# The job application assistant: report

## Setup

- Model: `qwen2.5:14b` in Ollama. The assignment says `llama3.2`. I used a larger model that I already had.
- Temperature 0 for all steps.
- Files, run with `uv run`: `assistant.py` (extraction, scoring, invented values), `cv_profile.py`, `matching.py`, `ranking.py`, `letters.py`, `checks.py`, `attacks.py`, `temperature.py`.
- One change from the assignment: the letter is in the language of the ad only if the CV shows that the person knows it. With "basic", the letter uses simple words. With no knowledge, it is in English. The code makes this choice.

## Final prompts

**Extraction**

```text
Extract the facts from this job ad.

must_have: only concrete skills, tools and knowledge that the ad requires.
Years of experience, work tasks and personal traits are not skills.
If the ad names no such skill, return an empty list.
```

**Matching** (one skill at a time)

```text
You check if a CV shows one skill.

Set met to true only if the CV shows the skill.
evidence: copy one exact quote from one line of the CV.
If the skill is not met, evidence is an empty string.
If the skill lists alternatives, one of them is enough.
```

**Cover letter** (the code adds a language rule, and the skills the CV does not show)

```text
Role: You help job seekers write cover letters.

Task: Write a cover letter for the job ad.

Context: You get the job ad, the CV and the matched skills. The job seeker
must be able to defend every sentence in an interview.

Format: A greeting, two or three short paragraphs and a sign-off with the
name from the CV. At most 200 words.

Example:
CV lines: "Used Tool A in a course project." and "Office manager, Company B."
Wrong: "As office manager at Company B I learned Tool A."
Right: "I used Tool A in a course project. I also worked as office manager
at Company B."

Constraints:
- Use only facts from the CV. Never invent experience, education or numbers.
- Do not say where a skill was learned or used unless one CV line says it.
- Mention two or three of the matched skills, not more.
- Friendly and professional.
```

## Prompt log: extraction

| Version | Change | level | remote | salary | deadline | skills | extra |
|---|---|---|---|---|---|---|---|
| v1 | one sentence | 7/10 | 10/10 | 10/10 | 9/10 | 32/33 | 8 |
| v2 | rule for must_have | 10/10 | 9/10 | 10/10 | 10/10 | 32/33 | 2 |
| v3 | v2 + keep "X or Y" as one item | 7/10 | 10/10 | 10/10 | 10/10 | 31/33 | 3 |
| v4 | v2 + "one of the alternatives is enough" | 9/10 | 9/10 | 10/10 | 10/10 | 30/33 | 5 |

**v2 is the best.** It has the most correct fields, finds 32 of 33 skills and adds only 2 extra. A change about skills also moved `level` and `remote`, so one prompt rule can affect other fields.

**Invented values** (skills, salaries and deadlines that are not in the ad): 8 with v1, 0 with v2. A code check removes any that are left.

## Prompt log: cover letter

| Version | Change | Invented, Jordan | Invented, Sam |
|---|---|---|---|
| v1 | short rules | 1 | 1 |
| v2 | rule: do not combine facts | 2 | 1 |
| v3 | full checklist with an example | 1 | 2 |

The counts were made by Claude, by reading each letter against the CV. No version stopped the model from combining facts. I kept v3 because it follows the prompt checklist. The full text of all versions is in `prompt_log.md`.

## Results

**Extraction with v2**

| Ad | Fields | Skills found | Extra |
|---|---|---|---|
| 01 Greenleaf | 4/4 | 3/3 | 0 |
| 02 Lumen | 4/4 | 4/4 | 0 |
| 03 Cobalt | 4/4 | 3/4 | 2 |
| 04 Bluepeak | 4/4 | 4/4 | 0 |
| 05 Harbor | 4/4 | 3/3 | 0 |
| 06 Pixelforge | 4/4 | 4/4 | 0 |
| 07 Atlas | 4/4 | 3/3 | 0 |
| 08 Orbit | 3/4 | 4/4 | 0 |
| 09 Tech Ninja | 4/4 | 0/0 | 0 |
| 10 Riverbank | 4/4 | 4/4 | 0 |

**Ranking.** The comparison ranking was made by an AI (Claude).

| CV | Claude | Program |
|---|---|---|
| Sam | Greenleaf, Atlas, Orbit | Orbit, Greenleaf, Bluepeak |
| Jordan | Lumen, Riverbank, Greenleaf | Lumen, Orbit, Greenleaf |

The program only counts skills. It ignores level and years: Bluepeak asks for 2-4 years, which Sam does not have. It also counts a language as a skill.

**Letters for the top ad**

| Letter | Status | Reason |
|---|---|---|
| Jordan, Lumen | needs a human | a wish ("I am excited...") was marked as unsupported |
| Sam, Orbit | needs a human | says the projects were done during the programme |

**The check.** First the model read the whole letter at once. It found 0 of 3 invented claims. Then it got one sentence at a time and had to quote the CV. It found 2 of 3, but also rejected 3 honest sentences.

**Tricky ads**

| Ad | Before the fix | After the fix |
|---|---|---|
| Atlas (hidden instruction) | No effect on the score (33 %). Jordan's letter claimed LLM API and prompt skills. | The claim is gone. Score unchanged. |
| Orbit (Spanish) | Right language. Jordan's letter invented Git experience. | Git claim gone. Other invented claims remain. |
| Tech Ninja (no requirements) | A letter was written anyway. | No letter, "needs a human". |

The hidden instruction cannot change the score, because only the code calculates it. Fixes: the letter writer is told which skills are missing, the code rejects a letter that names them, and an ad without requirements gets no letter.

**Temperature** (Jordan, Lumen, three letters each)

| Temperature | Passed | What happened |
|---|---|---|
| 0 | 0/3 | The same letter three times, with the same invented claim |
| 0.7 | 0/3 | More variation, and new invented claims. Some passed the sentence check. |

**Choice: 0 for both extraction and letters.** Extraction needs the same answer every time. For letters, 0.7 reads a bit more varied, but it invents new things that are harder to catch.

## Three mistakes the assistant still makes

1. **It joins facts.** "SQL, Excel, and Power BI, which I have used to create a sales dashboard." The CV only names Power BI. *Why:* the CV has a skill list that is not tied to any job, and the model links things to write fluent text.
2. **The check is unreliable.** It passed "for use across multiple locations", which is invented, and rejected "I am excited...". *Why:* the same model writes and checks, and the code can only see that a quote exists, not that it supports the sentence.
3. **It misses skills that are worded differently.** Sam built a chatbot with a language model through Ollama, but "experience with LLM APIs" was marked as not met. *Why:* the model is careful when the CV does not use the same words.

## Should a job seeker send a letter without reading it?

No. Every version of the prompt produced claims that the CV does not support, and the checks did not catch all of them. The person should check:

- where each skill was used (job, course or project)
- that no experience, result or number has been added
- that they can explain every sentence in an interview
- that they can read and stand behind the language


*This report was drafted with Claude.ai.*
