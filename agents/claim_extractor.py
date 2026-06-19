import re

def extract_claim_details(user_claim: str, claim_object: str) -> dict:

    text = user_claim.lower()

    issue_type = _extract_issue(text)
    object_part = _extract_part(text)

    return {
        "issue_type": issue_type,
        "object_part": object_part
    }


def _extract_issue(text: str) -> str:

    issue_keywords = {
        "dent": ["dent", "dented"],
        "scratch": ["scratch", "scratched"],
        "crack": ["crack", "cracked"],
        "glass_shatter": ["shatter", "shattered"],
        "broken_part": ["broken", "damaged"],
        "missing_part": ["missing"],
        "torn_packaging": ["torn"],
        "crushed_packaging": ["crushed"],
        "water_damage": ["water damage", "wet"],
        "stain": ["stain", "stained"],
    }

    for issue, keywords in issue_keywords.items():
        for keyword in keywords:
            if keyword in text:
                return issue

    return "unknown"


def _extract_part(text: str) -> str:

    part_keywords = {

        # Car
        "front_bumper": ["front bumper"],
        "rear_bumper": ["rear bumper"],
        "door": ["door", "door panel"],
        "hood": ["hood"],
        "windshield": ["windshield", "front glass"],
        "side_mirror": ["side mirror", "mirror"],
        "headlight": ["headlight"],
        "taillight": ["taillight"],
        "fender": ["fender"],
        "quarter_panel": ["quarter panel"],

        # Laptop
        "screen": ["screen", "display"],
        "keyboard": ["keyboard"],
        "trackpad": ["trackpad"],
        "hinge": ["hinge"],
        "lid": ["lid"],
        "corner": ["corner"],
        "port": ["port"],
        "base": ["base"],

        # Package
        "box": ["box"],
        "package_corner": ["package corner"],
        "package_side": ["package side"],
        "seal": ["seal"],
        "label": ["label"],
        "contents": ["contents", "inside item"],
        "item": ["item"],
    }

    for part, keywords in part_keywords.items():
        for keyword in keywords:
            if keyword in text:
                return part

    return "unknown"