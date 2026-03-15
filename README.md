# Fibonacci Calculator API — VCC Assignment 3

**Student:** Allabaksh S (M25AI2123)

## Description

A cloud-deployable Fibonacci computation service built with FastAPI. The API computes Fibonacci sequences using both iterative (efficient) and naive recursive (CPU-intensive) approaches. A resource monitor tracks system usage and triggers auto-scaling on AWS EC2 when load exceeds defined thresholds.

## Features

- **Iterative Fibonacci** — Computes sequences up to n=100,000 efficiently
- **Recursive Fibonacci** — Naive recursion (n up to 45) for CPU stress testing
- **Resource Monitoring** — Real-time CPU, memory, and disk tracking via psutil
- **Auto-Scaling** — Automatic EC2 instance provisioning and termination via Boto3
- **Stress Testing** — Concurrent request generator using httpx and ThreadPoolExecutor

## Project Structure

```
fibonacci_calculator_api/
├── app/
│   └── main.py              # FastAPI application
├── monitor/
│   └── monitor.py           # Resource usage monitor
├── scaling/
│   └── auto_scale.py        # EC2 auto-scaling logic
├── deployment/
│   └── user_data.sh         # EC2 startup script
├── stress_test/
│   └── run_stress.py        # Concurrent stress test runner
├── docs/
│   ├── step_by_step_guide.md
│   ├── report.md
│   ├── architecture.md
│   └── video_script.md
├── requirements.txt
└── README.md
```

## Setup

1. **Clone the repository:**
   ```bash
   git clone https://github.com/allabaksh-s/fibonacci-calculator-api.git
   cd fibonacci-calculator-api
   ```

2. **Install dependencies:**
   ```bash
   pip install -r requirements.txt
   ```

3. **Run the API server:**
   ```bash
   uvicorn app.main:app --host 0.0.0.0 --port 8000 --reload
   ```

4. **Start the resource monitor (separate terminal):**
   ```bash
   python monitor/monitor.py
   ```

## API Endpoints

| Method | Endpoint                    | Description                              |
|--------|-----------------------------|------------------------------------------|
| GET    | `/`                         | Health check                             |
| GET    | `/fibonacci/{n}`            | Iterative Fibonacci (n: 1–100,000)       |
| GET    | `/fibonacci/recursive/{n}`  | Recursive Fibonacci (n: 1–45, CPU-heavy) |

### Example Requests

```bash
# Health check
curl http://localhost:8000/

# Iterative — fast, supports large n
curl http://localhost:8000/fibonacci/50

# Recursive — CPU-intensive, for stress testing
curl http://localhost:8000/fibonacci/recursive/40
```

### Example Response (Iterative)

```json
{
  "input_n": 50,
  "nth_value": "7778742049",
  "total_computed": 50,
  "computation_time_seconds": 0.000012,
  "sequence": ["0", "1", "1", "2", "3", "5", "8", "..."],
  "note": "Full sequence returned."
}
```

## How to Run Stress Test

1. Start the API server.
2. In a separate terminal:
   ```bash
   python stress_test/run_stress.py
   ```
3. Monitor resource usage in another terminal:
   ```bash
   python monitor/monitor.py
   ```

## AWS Deployment

Configure AWS credentials, then:
```bash
python scaling/auto_scale.py up
```

To terminate:
```bash
python scaling/auto_scale.py down
```

## License

Academic project — VCC Assignment 3, IIIT Bangalore.
