import json
from pathlib import Path

from main import handler


def main():
    output_path = Path(__file__).parent.parent / "ingestion" / "output.txt"
    required_fields = {"job_id", "policy_number", "claim_text", "policy_text"}

    for line in output_path.read_text(encoding="utf-8").splitlines():
        try:
            payload = json.loads(line)
        except json.JSONDecodeError:
            continue

        if isinstance(payload, dict) and required_fields.issubset(payload):
            event = {field: payload[field] for field in required_fields}
            result = handler(event, None)
            print(json.dumps(result, indent=2))
            return

    raise RuntimeError(
        f"Could not find or parse a JSON payload with required fields {sorted(required_fields)} "
        f"in {output_path}"
    )


if __name__ == "__main__":
    main()
