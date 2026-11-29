"""
installer/run_full_verification_suite.py — Automated Test Runner & Diagnostic Logger
J.A.R.V.I.S. MARK LVII

Executes every test suite sequentially, recording:
1. Exact start and end timestamps (ISO 8601)
2. Stdout and stderr logs
3. Process returncode / exit code
4. Formatted summary in logs/TEST_RUNNER_SUMMARY.json
"""

import json
import os
import subprocess
import sys
import time
from pathlib import Path

BASE_DIR = Path(__file__).resolve().parent.parent
LOGS_DIR = BASE_DIR / "logs"
LOGS_DIR.mkdir(parents=True, exist_ok=True)


def run_command(name: str, cmd: list[str], log_file: Path) -> dict:
    print(f"\n[TEST SUITE] Starting: {name}...")
    start_time = time.strftime("%Y-%m-%d %H:%M:%S")
    t0 = time.time()

    proc = subprocess.run(cmd, cwd=str(BASE_DIR), capture_output=True, text=True)

    elapsed = time.time() - t0
    end_time = time.strftime("%Y-%m-%d %H:%M:%S")

    output = f"COMMAND: {' '.join(cmd)}\nSTART: {start_time}\nEND:   {end_time}\nELAPSED: {elapsed:.2f}s\nEXIT_CODE: {proc.returncode}\n\n--- STDOUT ---\n{proc.stdout}\n--- STDERR ---\n{proc.stderr}\n"
    log_file.write_text(output, encoding="utf-8")

    status = "PASSED" if proc.returncode == 0 else "FAILED"
    print(f"[TEST SUITE] {name}: {status} (Exit Code: {proc.returncode}, Elapsed: {elapsed:.2f}s)")
    return {
        "suite_name": name,
        "command": cmd,
        "start_time": start_time,
        "end_time": end_time,
        "elapsed_seconds": round(elapsed, 2),
        "exit_code": proc.returncode,
        "status": status,
        "log_path": str(log_file),
    }


def main():
    print("=" * 75)
    print("  J.A.R.V.I.S. MARK LVII — COMPLETE VERIFICATION TEST SUITE RUNNER")
    print("=" * 75)

    suites = [
        ("Master Test Suite (14 tests)", [sys.executable, "-m", "unittest", "tests/test_mark_lvii_master.py"], LOGS_DIR / "test_master.log"),
        ("End-to-End Verification (8 tests)", [sys.executable, "-m", "unittest", "tests/test_end_to_end_verification.py"], LOGS_DIR / "test_e2e.log"),
        ("Migration & Rollback (2 tests)", [sys.executable, "-m", "unittest", "tests/test_migration_rollback.py"], LOGS_DIR / "test_migration.log"),
        ("Sir Delivery Practical Acceptance (6 tests)", [sys.executable, "-m", "unittest", "tests/test_sir_delivery_practical.py"], LOGS_DIR / "test_sir_delivery.log"),
        ("All Discovered Unit Tests (30 tests)", [sys.executable, "-m", "unittest", "discover", "tests"], LOGS_DIR / "test_discover_all.log"),
        ("Provider Engine Regression (99 tests)", [sys.executable, "-m", "providers._tests"], LOGS_DIR / "test_providers.log"),
    ]

    results = []
    for name, cmd, log_path in suites:
        res = run_command(name, cmd, log_path)
        results.append(res)
        # If this was the provider test suite, mirror output to the original provider test files
        if "Provider Engine Regression" in name:
            p_run_log = LOGS_DIR / "provider_tests_run.log"
            p_exit_txt = LOGS_DIR / "provider_tests_exit_code.txt"
            p_run_log.write_text(log_path.read_text(encoding="utf-8"), encoding="utf-8")
            p_exit_txt.write_text(str(res["exit_code"]) + "\n", encoding="utf-8")

    summary_file = LOGS_DIR / "TEST_RUNNER_SUMMARY.json"
    summary_file.write_text(json.dumps(results, indent=2), encoding="utf-8")

    all_passed = all(r["exit_code"] == 0 for r in results)
    print("\n" + "=" * 75)
    if all_passed:
        print("  ✅ ALL TEST SUITES COMPLETED WITH EXIT CODE 0 — ZERO DEFECTS FOUND.")
    else:
        print("  ❌ SOME TEST SUITES ENCOUNTERED FAILURES.")
    print("  Summary saved to: " + str(summary_file))
    print("=" * 75)
    return 0 if all_passed else 1


if __name__ == "__main__":
    sys.exit(main())
