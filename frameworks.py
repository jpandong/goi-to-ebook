"""
The two PEMANDU frameworks Idris Jala teaches, used to tag chapters.

Source: pemandu.org/our-methodology-6-secrets-of-transformation/ and
pemandu.org/our-methodology-8-step-bfr/. The 6 Secrets are the "being" of
transformational leadership; the 8-Step BFR Methodology is the "doing".

Any episode that substantively discusses one of these gets a full long read
and a badge for each item it covers.
"""

SIX_SECRETS = [
    ("S1", "Playing the Game of the Impossible",
     "Set targets that look impossible, so people stop tinkering and find a fundamentally new way."),
    ("S2", "Anchoring on a True North",
     "One guiding direction that every decision is tested against; work backwards from it to the outputs that move the needle."),
    ("S3", "Delivering Discipline of Action",
     "Relentless, granular execution and follow-through: owners, deadlines, weekly reviews, no slippage."),
    ("S4", "Exercising Situational Leadership",
     "Read the signs in the organisation and switch leadership style to suit the situation."),
    ("S5", "Building Winning Coalitions",
     "Win over the stakeholders, including opponents, whose support the transformation needs."),
    ("S6", "Accepting Divine Intervention",
     "Accept that a leader controls effort, not outcomes; stay calm about what is outside your control."),
]

BFR_STEPS = [
    ("B1", "Strategic Workshop",
     "Senior decision-makers agree the True North and the few priorities that matter."),
    ("B2", "Labs",
     "Intensive working sessions that turn priorities into detailed plans: activities, owners, timelines, budgets, targets."),
    ("B3", "Open Days",
     "The lab plans are shown publicly to stakeholders for feedback before they are locked in."),
    ("B4", "Roadmap",
     "The plans are published as a roadmap that everyone can hold the organisation to."),
    ("B5", "KPI & Target",
     "KPIs cascaded from the top leader down to staff, aligned to the True North."),
    ("B6", "Implementation",
     "Weekly monitoring with dashboards and traffic lights, plus fast escalation of problems."),
    ("B7", "Validation",
     "External, independent checking that the results reported are real."),
    ("B8", "Annual Report",
     "A public account of results each year, including what fell short."),
]

ALL = {code: (name, desc) for code, name, desc in SIX_SECRETS + BFR_STEPS}


def framework_reference():
    """Plain-text list of both frameworks, for prompts."""
    lines = ["THE 6 SECRETS OF TRANSFORMATION (the 'being' of leadership):"]
    lines += [f"  {c}. {n}: {d}" for c, n, d in SIX_SECRETS]
    lines.append("THE 8-STEP BIG FAST RESULTS (BFR) METHODOLOGY (the 'doing'):")
    lines += [f"  {c}. {n}: {d}" for c, n, d in BFR_STEPS]
    return "\n".join(lines)
