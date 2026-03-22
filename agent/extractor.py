import json
from openai import OpenAI
from dotenv import load_dotenv

load_dotenv()
client = OpenAI()

TRAVEL_EXTRACTION_PROMPT = """
You are an insurance data extraction specialist.
Extract the following fields from this travel insurance application.
Return ONLY valid JSON. If a field is not mentioned, use null.

Fields to extract:
- applicant_name (string)
- age (integer)
- destination (string)
- departure_date (string)
- return_date (string)
- trip_duration_days (integer, calculate if dates given)
- trip_purpose (string: leisure/business/other)
- pre_existing_medical_conditions (list of strings, empty list if none)
- activities_planned (list of strings)
- luggage_value_gbp (number or null)
- prior_claims_count (integer or null)
- additional_notes (string or null)

Application text:
\"\"\"
{text}
\"\"\"

Return only the JSON object, no explanation.
"""

MOTOR_EXTRACTION_PROMPT = """
You are an insurance data extraction specialist.
Extract the following fields from this motor insurance application.
Return ONLY valid JSON. If a field is not mentioned, use null.

Fields to extract:
- applicant_name (string)
- age (integer)
- licence_type (string: full/provisional/foreign)
- years_licence_held (integer)
- vehicle_make (string)
- vehicle_model (string)
- vehicle_year (integer)
- engine_cc (integer or null)
- vehicle_value_gbp (number or null)
- annual_mileage (integer)
- vehicle_use (string: social/commuting/business_class1/business_class2/hire_and_reward)
- storage_location (string: garage/driveway/public_road)
- at_fault_claims_past_3_years (integer)
- convictions (list of strings, empty list if none)
- modifications (list of strings, empty list if none)
- additional_notes (string or null)

Application text:
\"\"\"
{text}
\"\"\"

Return only the JSON object, no explanation.
"""


def extract_risk_fields(text: str, insurance_type: str) -> dict:
    """
    Use GPT-4o to extract structured risk fields from
    raw application text. Returns a Python dict.
    """
    if insurance_type == "travel":
        prompt = TRAVEL_EXTRACTION_PROMPT.format(text=text)
    elif insurance_type == "motor":
        prompt = MOTOR_EXTRACTION_PROMPT.format(text=text)
    else:
        raise ValueError(f"Unknown insurance type: {insurance_type}")

    response = client.chat.completions.create(
        model="gpt-4o",
        messages=[
            {"role": "system", "content": "You are a precise insurance data extractor. Return only valid JSON."},
            {"role": "user", "content": prompt}
        ],
        temperature=0,
        response_format={"type": "json_object"}
    )

    raw = response.choices[0].message.content
    extracted = json.loads(raw)
    extracted["insurance_type"] = insurance_type
    return extracted
