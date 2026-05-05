import json


def safe_json_parse(output):
    if not isinstance(output, str):
        return None

    try:
        return json.loads(output)
    except json.JSONDecodeError:
        start = output.find("{")
        end = output.rfind("}")
        if start != -1 and end != -1 and start < end:
            try:
                return json.loads(output[start:end + 1])
            except json.JSONDecodeError:
                return None
    return None


def normalize_answer(answer):
    if answer is None:
        return ""
    text = str(answer).strip().upper()
    return " ".join(text.split())
