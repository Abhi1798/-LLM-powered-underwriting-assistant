import json
from openai import OpenAI
from dotenv import load_dotenv

load_dotenv()
client = OpenAI()

SCORING_PROMPT = """
You are a senior insurance underwriter. You have been given:
1. A structured summary of an applicant's risk profile
2. The relevant underwriting guidelines for this type of insurance

Your job is to assess the risk and produce a score.

APPLICANT RISK PROFILE:
{risk_fields}

RELEVANT UNDERWRITING GUIDELINES:
{rules}

Based on the above, produce a JSON response with these exact fields:
- risk_score (integer 1-10, where 1=very low risk, 10=very high risk)
- risk_factors (list of strings: each specific factor that influenced the score)
- green_flags (list of strings: positive factors that reduce risk)
- red_flags (list of strings: concerning factors that increase risk)
- recommended_loadings (list of strings: any premium loadings that apply based on guidelines)
- confidence (string: high/medium/low — how confident you are given available information)
- missing_information (list of strings: key information not provided that would affect the decision)

Be specific and reference the guidelines. Do not invent rules not in the guidelines.
Return only valid JSON.
"""


def score_risk(risk_fields: dict, relevant_rules: str) -> dict:
    """
    Use GPT-4o to reason over the extracted risk fields
    and retrieved underwriting rules, producing a risk score.
    """
    prompt = SCORING_PROMPT.format(
        risk_fields=json.dumps(risk_fields, indent=2),
        rules=relevant_rules
    )

    response = client.chat.completions.create(
        model="gpt-4o",
        messages=[
            {
                "role": "system",
                "content": (
                    "You are a senior insurance underwriter with 20 years of experience. "
                    "You reason carefully and always cite specific guidelines. "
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
