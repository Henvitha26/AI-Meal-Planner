# Software Metrics and Performance Evaluation

## Metrics

The enhancement is evaluated against the original project concepts using these measures:

| Metric | Purpose |
|---|---|
| Functional correctness | Percentage of acceptance cases passed |
| Test pass rate | Automated tests passing out of tests executed |
| Test coverage | Percentage of source statements exercised by pytest |
| User-data isolation | Whether one profile can access another profile's data |
| Defect density | Confirmed defects per source module |
| Response resilience | Whether AI service failure produces a usable fallback |
| Meal target accuracy | Whether knapsack-selected calories meet the meal target without overflow |
| Maintainability | Modularity, duplicated logic, and complexity of changed components |

## Measurement Method

Run the following commands after any implementation change:

```powershell
python -m pytest -q
python -m pytest --cov=. --cov-report=term-missing --cov-report=html
```

Record the test pass count and coverage percentage in the project test report. For performance measurements, repeat knapsack planning for the three real meal catalogs 100 times and record the average and maximum execution time. For database operations, measure representative create/read/update/delete operations over 100 repeated runs.

Do not compare raw test counts or timings alone. Report the test environment, Python version, and machine details with every result.

## Measured Test Evidence

Measured on Python 3.12.6 in the Windows project environment:

| Metric | Result |
|---|---|
| Automated test pass rate | 15/15 (100%) |
| Core statement coverage | 85% |
| `meal_utils.py` coverage | 69% |
| `wellness_store.py` coverage | 93% |
| Profile isolation checks | Passed |
| Calorie overflow checks | Passed |
| BMR regression checks | Passed |

The coverage scope excludes demo, prompt, legacy, and Streamlit presentation modules and measures the reusable core logic plus persistent data layer. The HTML report is available in `htmlcov/index.html`.

### Performance and Accuracy Method

- Measure repeated knapsack runs with the breakfast, lunch, and dinner catalogs.
- Report average and maximum elapsed milliseconds.
- Verify every result's calorie sum is less than or equal to the requested target.
- Measure profile create, read, update, and delete operations against a temporary SQLite database.
- Keep timing runs separate from correctness assertions so one slow environment is not mistaken for a functional defect.

## Results Interpretation

- A pass rate below 100% is an unresolved defect, not a release candidate.
- The knapsack should be preferred for exact target planning because it minimizes target overflow.
- The fallback should preserve meal usability when Groq is unavailable.
- SQLite profile isolation and local persistence provide measurable maintainability and privacy improvements over stateless sample logic.
- Any clock timing is informational; correctness and reproducibility take priority over micro-optimization.

## Current Critical Evaluation

The original design had meal selection and wellness concepts, but the enhanced implementation adds:

- Persistent SQLite storage instead of losing profile and log data between sessions.
- Password hashing and per-profile isolation.
- Unit conversion and BMR utility functions.
- A deterministic knapsack planner rather than random selection alone.
- Structured fallback behavior for unavailable or failed AI descriptions.
- Automated unit, integration, and regression tests.

These improvements increase maintainability and resilience, but AI output quality is externally dependent and cannot be measured without a controlled API dataset. The critical limitation is that service latency, model availability, and cost vary, so AI responses must be treated as optional enhancement rather than core functionality.
