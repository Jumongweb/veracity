"""Composition is permitted only where a ratified profile defines it (brief 13.4). Never averages states."""
from .errors import InvalidRequirement, RequirementNotRatified
from .models import AssessmentRecord

COMPOSITION = "any_not_established_then_any_indeterminate_then_all_established"


def validate_profile(p: dict) -> dict:
    for k in ("profile_id", "version", "status", "required_requirements", "composition"):
        if k not in p:
            raise InvalidRequirement(f"profile missing '{k}'")
    if p["composition"] != COMPOSITION:
        raise InvalidRequirement("unknown composition rule; composition must be defined by a ratified profile")
    return p


def compose(profile: dict, results: dict[str, AssessmentRecord]) -> dict:
    validate_profile(profile)
    if profile["status"] != "ratified":
        raise RequirementNotRatified("composition needs a ratified profile")
    missing = [r for r in profile["required_requirements"] if r not in results]
    bad = [r for r in profile["required_requirements"] if r in results and results[r].status != "completed"]
    if missing or bad:
        return {"status": "unavailable", "state": None, "reason": "required_sub_result_not_completed", "missing": missing + bad}
    states = [results[r].state for r in profile["required_requirements"]]
    if "NOT_ESTABLISHED" in states:
        state = "NOT_ESTABLISHED"
    elif "INDETERMINATE" in states:
        state = "INDETERMINATE"
    else:
        state = "ESTABLISHED"
    return {"status": "completed", "state": state, "profile": f"{profile['profile_id']}@{profile['version']}",
            "sub_results": {r: results[r].state for r in profile["required_requirements"]}}
