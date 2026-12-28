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