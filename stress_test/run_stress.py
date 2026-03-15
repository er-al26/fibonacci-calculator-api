"""
Stress Test Runner
VCC Assignment 3 - Allabaksh S (M25AI2123)

Sends concurrent requests to the Fibonacci API recursive endpoint
to generate CPU load for testing auto-scaling behavior.
"""

import httpx
import time
from concurrent.futures import ThreadPoolExecutor, as_completed

BASE_URL = "http://localhost:8000"
TEST_VALUES = [35, 38, 40, 42, 45]
NUM_WORKERS = 8
ROUNDS = 3


def send_request(n_val, req_id):
    """Send a single request to the recursive Fibonacci endpoint."""
    url = f"{BASE_URL}/fibonacci/recursive/{n_val}"
    t_start = time.perf_counter()

    try:
        with httpx.Client(timeout=300.0) as client:
            resp = client.get(url)
            elapsed = time.perf_counter() - t_start

            if resp.status_code == 200:
                data = resp.json()
                fib_val = data["nth_value"]
                comp_time = data["computation_time_seconds"]
                print(
                    f">> [Req {req_id}] n={n_val} | "
                    f"Result={fib_val} | "
                    f"Server compute: {comp_time}s | "
                    f"Total round-trip: {elapsed:.3f}s"
                )
                return {
                    "req_id": req_id,
                    "n": n_val,
                    "result": fib_val,
                    "server_time": comp_time,
                    "round_trip": elapsed,
                    "status": "success",
                }
            else:
                print(
                    f">> [Req {req_id}] n={n_val} | "
                    f"HTTP {resp.status_code}: {resp.text} | "
                    f"Elapsed: {elapsed:.3f}s"
                )
                return {
                    "req_id": req_id,
                    "n": n_val,
                    "status": "error",
                    "code": resp.status_code,
                    "round_trip": elapsed,
                }
    except Exception as e:
        elapsed = time.perf_counter() - t_start
        print(f">> [Req {req_id}] n={n_val} | EXCEPTION: {e} | Elapsed: {elapsed:.3f}s")
        return {
            "req_id": req_id,
            "n": n_val,
            "status": "exception",
            "error": str(e),
            "round_trip": elapsed,
        }


def run_stress_test():
    """Execute the full stress test suite."""
    print("=" * 65)
    print("  Fibonacci Calculator API - Stress Test")
    print("  VCC Assignment 3 - Allabaksh S (M25AI2123)")
    print("=" * 65)
    print(f">> Target: {BASE_URL}")
    print(f">> Test values (n): {TEST_VALUES}")
    print(f">> Concurrent workers: {NUM_WORKERS}")
    print(f">> Rounds: {ROUNDS}")
    print(f">> Total requests: {len(TEST_VALUES) * ROUNDS}")
    print("-" * 65)

    # Build task list
    tasks = []
    req_id = 0
    for _ in range(ROUNDS):
        for n_val in TEST_VALUES:
            req_id += 1
            tasks.append((n_val, req_id))

    results = []
    t_total_start = time.perf_counter()

    with ThreadPoolExecutor(max_workers=NUM_WORKERS) as executor:
        futures = {
            executor.submit(send_request, n_val, rid): (n_val, rid)
            for n_val, rid in tasks
        }

        for future in as_completed(futures):
            res = future.result()
            results.append(res)

    t_total = time.perf_counter() - t_total_start

    # Summary
    print("\n" + "=" * 65)
    print("  STRESS TEST SUMMARY")
    print("=" * 65)

    ok_results = [r for r in results if r["status"] == "success"]
    fail_results = [r for r in results if r["status"] != "success"]

    print(f">> Total requests sent: {len(results)}")
    print(f">> Successful: {len(ok_results)}")
    print(f">> Failed: {len(fail_results)}")
    print(f">> Total elapsed time: {t_total:.2f}s")

    if ok_results:
        rts = [r["round_trip"] for r in ok_results]
        svr = [r["server_time"] for r in ok_results]
        print(f">> Avg round-trip time: {sum(rts) / len(rts):.3f}s")
        print(f">> Max round-trip time: {max(rts):.3f}s")
        print(f">> Min round-trip time: {min(rts):.3f}s")
        print(f">> Avg server compute time: {sum(svr) / len(svr):.3f}s")

    if fail_results:
        print(f"\n>> Failed requests:")
        for r in fail_results:
            print(f"   - Req {r['req_id']}: n={r['n']} | {r.get('error', r.get('code', 'unknown'))}")

    print("=" * 65)
    print(">> Stress test complete.")


if __name__ == "__main__":
    run_stress_test()
