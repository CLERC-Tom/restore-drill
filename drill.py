import argparse
import json
import sys
from datetime import datetime, timezone
from pathlib import Path


def timestamp(value):
    if not isinstance(value, str):
        raise ValueError("Expected a timestamp")
    parsed = datetime.fromisoformat(value)
    if parsed.tzinfo is None:
        raise ValueError("Specify a UTC offset or Z")
    return parsed.astimezone(timezone.utc)


def measure(seconds, limit):
    if type(limit) is not int or limit < 0:
        raise ValueError("Targets must be non-negative integer seconds")
    return {"actual_s": seconds, "target_s": limit,
            "overrun_s": max(0, seconds - limit)}


def evaluate(record):
    fields = {"outage", "recovered_through", "validated", "rto_s", "rpo_s"}
    if not isinstance(record, dict) or set(record) != fields:
        raise ValueError("Required fields: " + ", ".join(sorted(fields)))
    outage = timestamp(record["outage"])
    point = timestamp(record["recovered_through"])
    ready = timestamp(record["validated"])
    if not point <= outage <= ready:
        raise ValueError("Expected recovered_through <= outage <= validated")
    rto = measure((ready - outage).total_seconds(), record["rto_s"])
    rpo = measure((outage - point).total_seconds(), record["rpo_s"])
    status = "missed" if rto["overrun_s"] or rpo["overrun_s"] else "met"
    return {"status": status, "rto": rto, "rpo": rpo}


def unique_fields(pairs):
    data = dict(pairs)
    if len(data) != len(pairs):
        raise ValueError("Duplicate JSON field")
    return data


def main():
    parser = argparse.ArgumentParser(description="Evaluate a recovery exercise offline.")
    parser.add_argument("record", type=Path)
    args = parser.parse_args()
    try:
        raw = args.record.read_text(encoding="utf-8")
        result = evaluate(json.loads(raw, object_pairs_hook=unique_fields))
    except (ValueError, OverflowError, OSError, RecursionError) as error:
        parser.error(str(error))
    print(json.dumps(result, indent=2))
    return int(result["status"] == "missed")


if __name__ == "__main__":
    sys.exit(main())
