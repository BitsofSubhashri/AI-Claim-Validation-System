from dotenv import load_dotenv

load_dotenv()
import os
import json
from PIL import Image
import google.generativeai as genai

GEMINI_API_KEY = os.environ.get("GEMINI_API_KEY")
MODEL_NAME = "gemini-2.5-flash-lite"

ALLOWED_ISSUE_TYPES = {
    "dent", "scratch", "crack", "glass_shatter", "broken_part",
    "missing_part", "torn_packaging", "crushed_packaging",
    "water_damage", "stain", "none", "unknown"
}

ALLOWED_OBJECT_PARTS = {
    "front_bumper", "rear_bumper", "door", "hood", "windshield",
    "side_mirror", "headlight", "taillight", "fender", "quarter_panel",
    "screen", "keyboard", "trackpad", "hinge", "lid", "corner", "port", "base",
    "box", "package_corner", "package_side", "seal", "label", "contents", "item",
    "body", "unknown"
}

ALLOWED_SEVERITY = {"none", "low", "medium", "high", "unknown"}

genai.configure(api_key=GEMINI_API_KEY)
_model = genai.GenerativeModel(MODEL_NAME)

PROMPT_TEMPLATE = """
You are reviewing photo evidence submitted for a damage claim.

Images are the PRIMARY source of truth.

Do not assume damage from the user's written claim.
Only report what is actually visible in the images.

Claimed object type: {claim_object}
Number of images provided: {num_images}

OBJECT-SPECIFIC RULES

If claim_object = car:
Allowed parts:
front_bumper, rear_bumper, door, hood, windshield,
side_mirror, headlight, taillight, fender, quarter_panel

If claim_object = laptop:
Allowed parts:
screen, keyboard, trackpad, hinge, lid, corner, port, base

If claim_object = package:
Allowed parts:
box, package_corner, package_side, seal, label, contents, item

Never select parts from another object category.

ISSUE DEFINITIONS

dent = surface pushed inward
scratch = visible scrape or surface mark
crack = visible fracture line
glass_shatter = shattered glass pattern
broken_part = physically broken component
missing_part = component absent
torn_packaging = ripped packaging
crushed_packaging = compressed packaging
water_damage = visible liquid or water damage
stain = discoloration mark

If uncertain, choose unknown.
Do NOT default to broken_part.

Determine:

1. visible_issue
Must be EXACTLY one of:
dent, scratch, crack, glass_shatter, broken_part,
missing_part, torn_packaging, crushed_packaging,
water_damage, stain, none, unknown

2. visible_part
Must be EXACTLY one valid part for the claimed object type.

3. severity
Must be EXACTLY one of:
none, low, medium, high, unknown

4. valid_image
true if at least one image is clear and relevant.
false if unusable, blurry, irrelevant, or unrelated.

5. supporting_image_index
List of image indexes (0-based) that support the detected issue.

Respond ONLY with a JSON object.
Do not use markdown.
"""


def analyze_images(image_paths: list, claim_object: str) -> dict:
    images, valid_paths = _load_images(image_paths)

    if not images:
        return _empty_result(image_paths)

    raw_response = _call_gemini_vision(images, claim_object, len(images))
    parsed = _parse_response(raw_response)
    validated = _validate_result(parsed)

    validated["supporting_image_ids"] = _map_indices_to_ids(
        validated.pop("supporting_image_index", []), valid_paths
    )

    return validated


def _load_images(image_paths: list):
    images = []
    valid_paths = []

    for path in image_paths:
        try:
            img = Image.open(path).convert("RGB")
            img.load()
            images.append(img)
            valid_paths.append(path)
        except Exception as e:
            print(f"[image_analyzer] Failed to open {path}: {e}")
            continue

    return images, valid_paths


def _call_gemini_vision(images: list, claim_object: str, num_images: int) -> str:
    prompt = PROMPT_TEMPLATE.format(
        claim_object=claim_object,
        num_images=num_images
    )

    content = [prompt] + images

    try:
        response = _model.generate_content(content)
        return _extract_text(response)

    except Exception as e:

        if "429" in str(e):
            print("[image_analyzer] Rate limit hit. Waiting 35 seconds...")

            import time
            time.sleep(35)

            try:
                response = _model.generate_content(content)
                return _extract_text(response)
            except Exception:
                pass

        print(f"[image_analyzer] Gemini vision call failed: {e}")
        return ""
    
def _extract_text(response) -> str:
    try:
        return response.text
    except (ValueError, AttributeError):
        pass

    try:
        parts = response.candidates[0].content.parts
        return "".join(getattr(p, "text", "") for p in parts)
    except (AttributeError, IndexError):
        return ""


def _parse_response(raw_response: str) -> dict:
    cleaned = raw_response.strip()

    if cleaned.startswith("```"):
        cleaned = cleaned.strip("`")
        if cleaned.lower().startswith("json"):
            cleaned = cleaned[4:]
        cleaned = cleaned.strip()

    try:
        return json.loads(cleaned)
    except (json.JSONDecodeError, ValueError):
        return {}


def _validate_result(result: dict) -> dict:
    issue = result.get("visible_issue", "unknown")
    part = result.get("visible_part", "unknown")
    severity = result.get("severity", "unknown")
    valid_image = result.get("valid_image", False)
    supporting_index = result.get("supporting_image_index", [])

    if issue not in ALLOWED_ISSUE_TYPES:
        issue = "unknown"
    if part not in ALLOWED_OBJECT_PARTS:
        part = "unknown"
    if severity not in ALLOWED_SEVERITY:
        severity = "unknown"
    if not isinstance(valid_image, bool):
        valid_image = False
    if not isinstance(supporting_index, list):
        supporting_index = []

    return {
        "visible_issue": issue,
        "visible_part": part,
        "severity": severity,
        "valid_image": valid_image,
        "supporting_image_index": supporting_index,
    }


def _map_indices_to_ids(indices: list, valid_paths: list) -> list:
    ids = []
    for i in indices:
        if isinstance(i, int) and 0 <= i < len(valid_paths):
            filename = os.path.basename(valid_paths[i])
            image_id = os.path.splitext(filename)[0]
            ids.append(image_id)
    return ids


def _empty_result(image_paths: list) -> dict:
    return {
        "visible_issue": "unknown",
        "visible_part": "unknown",
        "severity": "unknown",
        "valid_image": False,
        "supporting_image_ids": [],
    }