"""
Fibonacci Calculator API
VCC Assignment 3 - Allabaksh S (M25AI2123)

FastAPI application providing Fibonacci computation endpoints.
Supports iterative (efficient) and recursive (CPU-intensive) modes.
"""

from fastapi import FastAPI, HTTPException
from fastapi.responses import JSONResponse
import time

app = FastAPI(
    title="Fibonacci Calculator API",
    description="Compute Fibonacci sequences with auto-scaling cloud support",
    version="1.0.0",
)


# ---------- Health Check ----------

@app.get("/")
def root():
    """Health check endpoint."""
    return {
        "status": "running",
        "service": "Fibonacci Calculator API",
        "student": "Allabaksh S (M25AI2123)",
        "version": "1.0.0",
    }


# ---------- Iterative Fibonacci ----------

def fib_iterative(n: int):
    """Compute Fibonacci sequence iteratively up to the nth number."""
    fib_seq = [0, 1]
    if n == 1:
        return [0]
    if n == 2:
        return fib_seq
    for _ in range(2, n):
        fib_seq.append(fib_seq[-1] + fib_seq[-2])
    return fib_seq


@app.get("/fibonacci/{n}")
def compute_fibonacci(n: int):
    """
    Compute Fibonacci sequence up to the nth number using iterative approach.

    - **n**: Position in Fibonacci sequence (1 <= n <= 100000)
    - Returns: sequence (capped at first 100), nth_value, total_computed,
      computation_time_seconds, input_n
    """
    if n < 1 or n > 100000:
        raise HTTPException(
            status_code=400,
            detail="Input n must be >= 1 and <= 100000.",
        )

    t_start = time.perf_counter()
    fib_seq = fib_iterative(n)
    comp_time = time.perf_counter() - t_start

    n_val = fib_seq[-1]
    display_seq = fib_seq[:100]

    return JSONResponse(content={
        "input_n": n,
        "nth_value": str(n_val),
        "total_computed": len(fib_seq),
        "computation_time_seconds": round(comp_time, 6),
        "sequence": [str(v) for v in display_seq],
        "note": f"Sequence capped at first 100 of {len(fib_seq)} values for display."
            if len(fib_seq) > 100 else "Full sequence returned.",
    })


# ---------- Recursive Fibonacci (CPU-intensive, for stress testing) ----------

def fib_recursive(n: int) -> int:
    """Naive recursive Fibonacci - intentionally slow for stress testing."""
    if n <= 0:
        return 0
    if n == 1:
        return 1
    return fib_recursive(n - 1) + fib_recursive(n - 2)


@app.get("/fibonacci/recursive/{n}")
def compute_fibonacci_recursive(n: int):
    """
    Compute nth Fibonacci number using naive recursion (no memoization).
    Intentionally CPU-intensive for stress testing.

    - **n**: Position in Fibonacci sequence (1 <= n <= 45)
    - Returns: nth_value, computation_time_seconds, input_n, method
    """
    if n < 1 or n > 45:
        raise HTTPException(
            status_code=400,
            detail="Recursive mode: n must be >= 1 and <= 45.",
        )

    t_start = time.perf_counter()
    n_val = fib_recursive(n)
    comp_time = time.perf_counter() - t_start

    return JSONResponse(content={
        "input_n": n,
        "nth_value": str(n_val),
        "computation_time_seconds": round(comp_time, 6),
        "method": "naive_recursive",
        "note": "Naive recursion used — computation time grows exponentially.",
    })


# ---------- Run with Uvicorn ----------

if __name__ == "__main__":
    import uvicorn
    uvicorn.run("app.main:app", host="0.0.0.0", port=8000, reload=True)
