"""SentinelLog v0.1: summarize a simple, synthetic login log."""
import argparse
import re
from collections import Counter
from ipaddress import ip_address
from pathlib import Path

SAMPLE = Path(__file__).parent / "samples" / "login.log"
TIME = re.compile(r"(?:[01][0-9]|2[0-3]):[0-5][0-9]:[0-5][0-9]")


def analyze(lines):
    successes = 0
    failures = Counter()
    skipped = 0
    for line in lines:
        fields = line.split()
        if not fields:
            continue
        if len(fields) != 5:
            skipped += 1
            continue
        timestamp, event, result, user, source = fields
        if (not TIME.fullmatch(timestamp) or event != "Login"
                or result not in ("Success", "Failed") or "%" in source):
            skipped += 1
            continue
        try:
            address = str(ip_address(source))
        except ValueError:
            skipped += 1
            continue
        if result == "Success":
            successes += 1
        else:
            failures[address] += 1
    return successes, failures, skipped


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("path", nargs="?", type=Path, default=SAMPLE)
    args = parser.parse_args()
    try:
        with args.path.open(encoding="utf-8-sig") as stream:
            successes, failures, skipped = analyze(stream)
    except (OSError, UnicodeError) as error:
        parser.error(str(error))

    failed = sum(failures.values())
    print("========== SentinelLog v0.1 ==========")
    print(f"File: {args.path.name}")
    print(f"Total Events:       {successes + failed}")
    print(f"Successful Logins:  {successes}")
    print(f"Failed Logins:      {failed}")
    print(f"Skipped Lines:      {skipped}")
    print("\nFailed Login Sources:")
    if not failures:
        print("  None")
    for address, count in failures.most_common():
        print(f"  {address} -> {count} failed")
    print("======================================")


if __name__ == "__main__":
    main()

