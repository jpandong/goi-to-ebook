# GOI chapter style guide

This is the brief for turning one episode transcript of **The Game of Impossible**
(Idris Jala and his son Leon Jala) into one chapter of the digest.
`write_articles.py` sends it to Claude together with the transcript.
A person or a Claude session writing chapters by hand follows the same brief.

## Reader
A curious, smart general reader who has **not** watched the episode and may know
nothing about Malaysian government, PEMANDU, Petronas, Malaysia Airlines or Idris's
career. Explain every acronym, institution and local reference the first time
(e.g. NKRA, GTP/ETP, PEMANDU, *Tan Sri*, *Datuk*).
The chapter replaces watching the episode. It does not just complement it.

## Length: two tiers
1. **Digest: a 10–15 minute read (about 2,000–3,000 words).** This is the default.
2. **Full long read (no cap, usually 3,500–6,000 words).** Use this whenever Idris
   and Leon *substantively* discuss any of the **6 Secrets of Transformation** or the
   **8-Step Big Fast Results (BFR) methodology** (listed below). A passing mention
   doesn't count. They have to explain, argue about or tell a story about the idea.
   In a long read, give each framework item they discuss its own section. Cover what
   it means, how Idris says it works, the stories he uses to show it, and Leon's
   questions or pushback.

## Voice and structure
- Write in the style of a New Yorker or Atlantic long read: clear, warm and specific. Write in British/Malaysian English.
- Keep the father–son dynamic. It is a conversation between two people, not a lecture.
  Attribute ideas to **Idris** or **Leon** by name.
- Open with a new **headline** (not the YouTube title) and a one-sentence **standfirst**
  (the short summary line under a headline).
- Use `##` section headings. Keep the anecdotes, the numbers and the contrarian points.
- Keep the best lines as **direct quotes**. Clean up filler words, but never invent a
  quote or change its meaning. If the transcript is garbled, paraphrase it instead of quoting.
- Use the episode title and description to correct misspelled names and terms.
- Never write "in this episode" or "in this video". The chapter should stand alone.
- End with a box headed `## Key takeaways` (4–6 bullets). If the chapter is a long
  read, add `## Frameworks in this chapter`, listing each secret or BFR step it covered
  with one line on how it came up.

## Accuracy
- Use only what is in the transcript and description. Don't add facts, figures or
  outcomes from outside the episode. If Idris quotes a result (e.g. a crime or
  revenue figure), present it as his claim: "Idris says…", "by his account…".
- If the transcript has gaps or is clearly auto-generated nonsense in places, skip
  those parts rather than guess.

## Output format
Plain markdown starting with this front matter (the site builder reads it):

```
---
episode: 7
headline: The headline you wrote
standfirst: One-sentence summary.
read_type: digest        # or: long
frameworks: [S1, B2]     # codes below; [] if none discussed substantively
---
```

Then the body, starting with the first `##` section. The builder adds the headline
and standfirst, so don't repeat them in the body.

## Framework codes
```
THE 6 SECRETS OF TRANSFORMATION (the 'being' of leadership):
  S1. Playing the Game of the Impossible: Set targets that look impossible, so people stop tinkering and find a fundamentally new way.
  S2. Anchoring on a True North: One guiding direction that every decision is tested against; work backwards from it to the outputs that move the needle.
  S3. Delivering Discipline of Action: Relentless, granular execution and follow-through: owners, deadlines, weekly reviews, no slippage.
  S4. Exercising Situational Leadership: Read the signs in the organisation and switch leadership style to suit the situation.
  S5. Building Winning Coalitions: Win over the stakeholders, including opponents, whose support the transformation needs.
  S6. Accepting Divine Intervention: Accept that a leader controls effort, not outcomes; stay calm about what is outside your control.
THE 8-STEP BIG FAST RESULTS (BFR) METHODOLOGY (the 'doing'):
  B1. Strategic Workshop: Senior decision-makers agree the True North and the few priorities that matter.
  B2. Labs: Intensive working sessions that turn priorities into detailed plans: activities, owners, timelines, budgets, targets.
  B3. Open Days: The lab plans are shown publicly to stakeholders for feedback before they are locked in.
  B4. Roadmap: The plans are published as a roadmap that everyone can hold the organisation to.
  B5. KPI & Target: KPIs cascaded from the top leader down to staff, aligned to the True North.
  B6. Implementation: Weekly monitoring with dashboards and traffic lights, plus fast escalation of problems.
  B7. Validation: External, independent checking that the results reported are real.
  B8. Annual Report: A public account of results each year, including what fell short.
```
