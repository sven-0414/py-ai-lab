# Prompt log: job ad extraction

Model: qwen2.5:14b, temperature 0

| Version | level | remote | salary | deadline | skills | extra |
|---|---|---|---|---|---|---|
| v1 | 7/10 | 10/10 | 10/10 | 9/10 | 32/33 | 8 |
| v2 | 10/10 | 9/10 | 10/10 | 10/10 | 32/33 | 2 |
| v3 | 7/10 | 10/10 | 10/10 | 10/10 | 31/33 | 3 |
| v4 | 9/10 | 9/10 | 10/10 | 10/10 | 30/33 | 5 |

In v2 the scorer first gave salary 9/10, because it did not treat "unspecified" as unknown. I fixed the scorer.

## v1 (start)

```text
Extract the facts from this job ad.
```

## v2 (added a rule for must_have)

```text
Extract the facts from this job ad.

must_have: only concrete skills, tools and knowledge that the ad requires.
Years of experience, work tasks and personal traits are not skills.
If the ad names no such skill, return an empty list.
```

## v3 (v2 + keep a choice as one item)

```text
Extract the facts from this job ad.

must_have: only concrete skills, tools and knowledge that the ad requires.
Years of experience, work tasks and personal traits are not skills.
If the ad gives a choice, keep it as one item, like "X or Y".
If the ad names no such skill, return an empty list.
```

## v4 (v2 + one of the alternatives is enough)

```text
Extract the facts from this job ad.

must_have: only concrete skills, tools and knowledge that the ad requires.
Years of experience, work tasks and personal traits are not skills.
If the skill lists alternatives, one of them is enough.
If the ad names no such skill, return an empty list.
```

## Best version

v2. It finds 32 of 33 skills with only 2 extra, and has the most correct fields.


# Prompt log: cover letter

Model: qwen2.5:14b, temperature 0. The code adds a language rule after the prompt.

"Invented" counts claims that the CV does not support. Checked by an AI (Claude).

| Version | Words Jordan / Sam | Invented Jordan | Invented Sam |
|---|---|---|---|
| v1 | 182 / 99 | 1: Excel skills from the store job | 1: projects done during the programme |
| v2 | 155 / 95 | 2: Excel from the store job, Power BI in the course project | 1: skills learned in the programme |
| v3 | 144 / 116 | 1: SQL and Excel used for the dashboard | 2: REST APIs in the churn model, projects done during the programme |

An earlier v1 run for Jordan also said SQL was used weekly in the store job.

## v1 (start)

```text
Write a cover letter for the job ad.

Rules:
- Use only facts from the CV. Never invent experience, education or numbers.
- Mention two or three of the matched skills and where they come from in the CV.
- At most 200 words.
- Friendly and professional.
```

## v2 (added a rule against combining facts)

```text
Write a cover letter for the job ad.

Rules:
- Use only facts from the CV. Never invent experience, education or numbers.
- Do not combine facts. Only say that a skill was used in a job, project or
  education if the CV says so.
- Mention two or three of the matched skills and where they come from in the CV.
- At most 200 words.
- Friendly and professional.
```

## v3 (full checklist with an example)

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

## Choice

v3. It follows the prompt checklist. No version stopped the model from combining facts, so the letters need a check after writing.