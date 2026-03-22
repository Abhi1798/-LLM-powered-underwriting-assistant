from dataclasses import dataclass
from ingestion.pdf_parser import extract_text_from_pdf, detect_insurance_type
from ingestion.text_cleaner import clean_text, truncate_for_llm
from rules.vector_store import retrieve_relevant_rules
from agent.extractor import extract_risk_fields
from agent.scorer import score_risk
from agent.decision import make_decision


@dataclass
class UnderwritingResult:
    insurance_type: str
    raw_text: str
    risk_fields: dict
    relevant_rules: str
    scoring_result: dict
    decision_result: dict

    @property
    def decision(self) -> str:
        return self.decision_result.get("decision", "UNKNOWN")

    @property
    def risk_score(self) -> int:
        return self.scoring_result.get("risk_score", 0)

    @property
    def letter(self) -> str:
        return self.decision_result.get("letter_to_applicant", "")

    @property
    def rationale(self) -> str:
        return self.decision_result.get("decision_rationale", "")


def run_underwriting_agent(pdf_file, insurance_type_override: str = None) -> UnderwritingResult:
    """
    Full pipeline:
    1. Extract text from PDF
    2. Detect insurance type (travel or motor)
    3. Extract structured risk fields using LLM
    4. Retrieve relevant underwriting rules from vector store
    5. Score the risk using LLM
    6. Make the final decision using LLM
    7. Return a structured UnderwritingResult

    pdf_file: a file-like object or path
    insurance_type_override: force 'travel' or 'motor' if auto-detection is wrong
    """

    # Step 1 — Extract and clean text
    print("Step 1: Extracting text from PDF...")
    raw_text = extract_text_from_pdf(pdf_file)
    clean = clean_text(raw_text)
    truncated = truncate_for_llm(clean)

    # Step 2 — Detect insurance type
    print("Step 2: Detecting insurance type...")
    insurance_type = insurance_type_override or detect_insurance_type(truncated)
    if insurance_type == "unknown":
        raise ValueError(
            "Could not detect insurance type from document. "
            "Please upload a travel or motor insurance application form."
        )
    print(f"  Detected: {insurance_type}")

    # Step 3 — Extract structured risk fields
    print("Step 3: Extracting risk fields with LLM...")
    risk_fields = extract_risk_fields(truncated, insurance_type)
    print(f"  Extracted {len(risk_fields)} fields")

    # Step 4 — Retrieve relevant rules from vector store
    print("Step 4: Retrieving relevant underwriting rules...")
    query = _build_rules_query(risk_fields, insurance_type)
    relevant_rules = retrieve_relevant_rules(query, insurance_type, k=8)
    print(f"  Retrieved {len(relevant_rules)} chars of rules")

    # Step 5 — Score the risk
    print("Step 5: Scoring risk with LLM...")
    scoring_result = score_risk(risk_fields, relevant_rules)
    print(f"  Risk score: {scoring_result.get('risk_score')}/10")

    # Step 6 — Make decision
    print("Step 6: Making underwriting decision...")
    decision_result = make_decision(risk_fields, scoring_result, relevant_rules)
    print(f"  Decision: {decision_result.get('decision')}")

    return UnderwritingResult(
        insurance_type=insurance_type,
        raw_text=raw_text,
        risk_fields=risk_fields,
        relevant_rules=relevant_rules,
        scoring_result=scoring_result,
        decision_result=decision_result,
    )


def _build_rules_query(risk_fields: dict, insurance_type: str) -> str:
    """
    Build a natural language query from the risk fields
    to use for vector store retrieval.
    """
    if insurance_type == "travel":
        parts = []
        if risk_fields.get("age"):
            parts.append(f"age {risk_fields['age']}")
        if risk_fields.get("destination"):
            parts.append(f"destination {risk_fields['destination']}")
        if risk_fields.get("pre_existing_medical_conditions"):
            parts.append(f"pre-existing conditions: {', '.join(risk_fields['pre_existing_medical_conditions'])}")
        if risk_fields.get("trip_duration_days"):
            parts.append(f"trip duration {risk_fields['trip_duration_days']} days")
        if risk_fields.get("activities_planned"):
            parts.append(f"activities: {', '.join(risk_fields['activities_planned'])}")
        return "travel insurance " + "; ".join(parts)

    elif insurance_type == "motor":
        parts = []
        if risk_fields.get("age"):
            parts.append(f"driver age {risk_fields['age']}")
        if risk_fields.get("at_fault_claims_past_3_years"):
            parts.append(f"{risk_fields['at_fault_claims_past_3_years']} at-fault claims")
        if risk_fields.get("convictions"):
            parts.append(f"convictions: {', '.join(risk_fields['convictions'])}")
        if risk_fields.get("annual_mileage"):
            parts.append(f"annual mileage {risk_fields['annual_mileage']}")
        if risk_fields.get("vehicle_use"):
            parts.append(f"vehicle use: {risk_fields['vehicle_use']}")
        return "motor insurance " + "; ".join(parts)

    return f"{insurance_type} insurance underwriting rules"
