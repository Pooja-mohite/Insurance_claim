import json
import sys

from main import handler


def main():
    try:
        event = json.load(sys.stdin)
    except json.JSONDecodeError as exc:
        raise RuntimeError("Could not parse payout event JSON from stdin") from exc

    result = handler(event, None)
    print(json.dumps(result, indent=2))


if __name__ == "__main__":
    main()
