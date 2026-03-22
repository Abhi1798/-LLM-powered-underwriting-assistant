import json
from openai import OpenAI
from dotenv import load_dotenv

load_dotenv()
client = OpenAI()

DECISION_PROMPT = """
You are a senior insurance underwriter writing a formal underwriting decision memo.

You have assessed this application and produced the following risk analysis:

RISK PROFILE:
{risk_fields}

RISK ASSESSMENT:
{scoring_result}

UNDERWRITING GUIDELINES APPLIED:
{rules}

Now produce the final underwriting decision as a JSON object with these fields:

- decision (string: exactly one of "ACCEPT", "REFER", "DECLINE")
- decision_rationale (string: 2-3 sentences in plain English explaining the decision)
- conditions (list of strings: any conditions or exclusions that apply if accepted)
- recommended_loadings (list of strings: premium loadings to apply, e.g. "+20% young driver loading")
- referral_reason (string or null: if REFER, explain exactly what needs senior review)
- letter_to_applicant (string: a short, professional, plain-English paragraph suitable to send
  to the applicant explaining the outcome — no jargon, empathetic tone)

Decision logic to follow:
- ACCEPT: risk score 1-4, no hard decline triggers in the guidelines
- REFER: risk score 5-6, or any factor that guidelines say needs senior review
- DECLINE: risk score 7-10, or any hard decline trigger explicitly stated in the guidelines

Always check for hard decline triggers first — these override the score.
Return only valid JSON.
"""


def make_decision(risk_fields: dict, scoring_result: dict, rules: str) -> dict:
    """
    Use GPT-4o to produce the final underwriting decision,
    conditions, and the letter to the applicant.
    """
    prompt = DECISION_PROMPT.format(
        risk_fields=json.dumps(risk_fields, indent=2),
        scoring_result=json.dumps(scoring_result, indent=2),
        rules=rules
    )

    response = client.chat.completions.create(
        model="gpt-4o",
        messages=[
            {
                "role": "system",
                "content": (
                    "You are a senior insurance underwriter producing formal decisions. "
                    "Be precise, fair, and always ground decisions in the guidelines provided. "
                    "Return only valid JSON."
                )
            },
            {"role": "user", "content": prompt}
        ],
        temperature=0.1,
        response_format={"type": "json_object"}
    )

    raw = response.choices[0].message.content
    return json.loads(raw)


def format_decision_badge(decision: str) -> tuple[str, str]:
    """Returns (emoji, colour_label) for displaying the decision in Streamlit."""
    mapping = {
        "ACCEPT": ("✅", "green"),
        "REFER":  ("🔶", "orange"),
        "DECLINE": ("❌", "red"),
    }
    return mapping.get(decision, ("❓", "gray"))
