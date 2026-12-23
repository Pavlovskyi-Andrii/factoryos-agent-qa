"""Evaluate one GitHub Checks API snapshot against a trusted policy."""
import argparse
import json
import re
import sys


def evaluate(head, required, snapshot):
    if not isinstance(head, str) or not re.fullmatch("[0-9a-f]{40}", head):
        raise ValueError("expected a full lowercase Git commit SHA")
    if not required or any(not isinstance(n, str) or not n.strip() for n in required):
        raise ValueError("provide at least one named check")
    if not isinstance(snapshot, dict):
        raise ValueError("expected a Checks API object")
    runs = snapshot.get("check_runs")
    count = snapshot.get("total_count")
    if not isinstance(runs, list) or type(count) is not int or count != len(runs):
        raise ValueError("incomplete check list, check pagination")
    if any(not isinstance(r, dict) for r in runs):
        raise ValueError("invalid check record")

    results = {}
    for name in required:
        matches = [r for r in runs if r.get("name") == name]
        if not matches:
            reason = "missing"
        elif len(matches) != 1:
            reason = "ambiguous"
        elif matches[0].get("head_sha") != head:
            reason = "wrong_commit"
        elif (not isinstance(matches[0].get("app"), dict) or
              matches[0]["app"].get("slug") != "github-actions"):
            reason = "unexpected_app"
        elif matches[0].get("status") != "completed":
            reason = "unfinished"
        elif matches[0].get("conclusion") != "success":
            reason = "unsuccessful"
        else:
            reason = "passed"
        results[name] = reason
    return {"head": head, "checks": results,
            "verified": all(value == "passed" for value in results.values())}


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--head", required=True)
    parser.add_argument("--require", action="append", required=True)
    args = parser.parse_args()
    try:
        report = evaluate(args.head, args.require, json.load(sys.stdin))
    except (ValueError, RecursionError) as error:
        parser.error(str(error))
    print(json.dumps(report, sort_keys=True))
    return 0 if report["verified"] else 1


if __name__ == "__main__":
    sys.exit(main())
