"""
Runs the extractor 50 times against an open-weight model — where these
failure modes actually happen, per the task. Cycles through 10 varied
messages 5 times each. Tallies outcomes and proves the "Done when"
criteria directly: zero crashes, every failure recovered or reported.
"""
from extractor import extract
from test_messages import TEST_MESSAGES

# Open-weight model, per the task's requirement. Smaller/weaker models
# are exactly where malformed JSON actually shows up in practice —
# a frontier closed model would make this whole exercise too easy to
# observe anything interesting.
MODEL = "mistralai/mistral-large-2512"

RUNS = 50


def main():
    results = []
    crashed = 0

    for i in range(RUNS):
        message = TEST_MESSAGES[i % len(TEST_MESSAGES)]
        print(f"Run {i + 1}/{RUNS}...", end=" ", flush=True)

        try:
            result = extract(message, model=MODEL)
            results.append(result)
            print(result.status)
        except Exception as exc:
            # This should be UNREACHABLE if extractor.py is correct —
            # extract() is designed to never raise. If this ever fires,
            # it means a crash genuinely happened and needs fixing.
            crashed += 1
            print(f"CRASHED: {type(exc).__name__}: {exc}")

    success = sum(1 for r in results if r.status == "success")
    recovered = sum(1 for r in results if r.status == "recovered")
    failed = sum(1 for r in results if r.status == "failed")

    print("\n" + "=" * 60)
    print("RESULTS")
    print("=" * 60)
    print(f"Total runs:        {RUNS}")
    print(f"Crashed (BAD):     {crashed}")
    print(f"Success (1st try): {success}")
    print(f"Recovered (retry): {recovered}")
    print(f"Failed (reported): {failed}")
    print()
    print(f"Zero crashes: {'YES' if crashed == 0 else 'NO - INVESTIGATE'}")
    print(f"Every non-success either recovered or cleanly reported: "
          f"{'YES' if (recovered + failed) == (RUNS - success - crashed) else 'NO'}")

    if failed > 0:
        print("\nClean failure details (for your task write-up):")
        for i, r in enumerate(results):
            if r.status == "failed":
                print(f"  run with error: {r.error}")


if __name__ == "__main__":
    main()