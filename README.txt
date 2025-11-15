Offline race-sim backend (minimal demo)

How to run:
1. Activate your python venv (optional)
2. python /mnt/data/race-sim/backend/main.py

What this produces:
- /mnt/data/race-sim/backend/analytics_output/run_demo_*.jsonl (tmp) and run_demo_final.json (consolidated)
- /mnt/data/race-sim/backend/analytics_output/risk_agent.pkl
- /mnt/data/race-sim/backend/analytics_output/summary.json (after running analyze_run.py)

Notes:
- This is a minimal deterministic backend to complete the project's backend surface.
- It's safe: no external network calls, uses small sleeps to simulate time
