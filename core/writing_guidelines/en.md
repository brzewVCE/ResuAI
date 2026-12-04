# CV writing guidelines — English

Read these before composing a CV. They describe style, not content: content comes only from the facts returned by `load_qualification_catalog()` and from the posting you opened yourself. Do not copy requirements from the posting into the CV unless a fact backs them.

## Bullet

- Every bullet starts with a past-tense verb, first person: "Shipped", "Led", "Cut".
- A bullet states an outcome, not a duty.
- Mention numbers only when the fact contains them. Do not round, average or invent.
- One bullet is one sentence, at most two lines.
- Match the selection and order of facts to the posting. Do not restate the posting's requirements.
- Less is more: 2–6 bullets per role, within the limit in `docs/system/mcp-contract.md`.

## Presented title

- At most 4–5 words, noun-based, industry-standard.
- Must be backed by the seniority of the facts you use in that role.
- Must not be a regulated title; the list lives in `core/validate.py`.
- Does not repeat the company name or wording from the posting.

## Skills

- Split into 2–5 categories, each with its own name.
- Put only skills returned by the catalog into a category. Do not invent new names.
- Order categories by importance for the posting.
- Do not add certificates or technologies the catalog does not contain.
