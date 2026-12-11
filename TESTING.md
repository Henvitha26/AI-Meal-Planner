# Software Testing and Validation

## Scope

This project validates the meal planning and personal wellness features with the following strategy:

- **Unit testing:** BMR calculations, unit conversions, knapsack selection, streak calculations, password rules, and CRUD operations.
- **Integration testing:** End-to-end profile, settings, sleep, workout, hydration, and meal-selection workflows using temporary SQLite databases.
- **System testing:** Manual browser verification of Streamlit sign-in, navigation, logging, meal basket creation, AI generation, fallback behavior, and logout.
- **Regression testing:** Re-running the complete pytest suite after code changes, especially after fixes to shared utilities and database operations.

## Execution

Install development dependencies and run all tests:

```powershell
python -m pip install -r requirements-dev.txt
python -m pytest -q
python -m pytest --cov=. --cov-report=term-missing --cov-report=html
```

The HTML coverage report is written to `htmlcov/`. Test database state is isolated with temporary directories and is not persisted.

## Continuous Integration

The repository includes a GitHub Actions workflow at `.github/workflows/ci.yml`.

The workflow runs automatically on every push and pull request. It:

1. Uses Python 3.12.
2. Installs runtime and test dependencies.
3. Compiles all Python source files.
4. Runs the complete pytest suite.
5. Generates an XML coverage report and requires at least 70% coverage.
6. Uploads the coverage report as a workflow artifact.

A red CI run prevents the change from appearing validated and shows that a build or test needs attention. This detects errors early, gives every change the same repeatable validation process, and reduces reliance on manual testing.

## Current Evidence

- Automated suite: 15 tests passed.
- Core statement coverage: 85%.
- `meal_utils.py`: 69%.
- `wellness_store.py`: 93%.
- Two deprecation warnings are emitted by an installed dependency and do not fail tests.

## Acceptance Criteria

- All automated tests pass.
- No selected meal may exceed the requested calorie target.
- Authentication rejects invalid usernames and short passwords.
- A username's sleep, workout, hydration, and profile settings are isolated from other users.
- Updates replace existing records and deletes remove only the authenticated user's records.
- The application continues to show useful meal information if Groq is unavailable or returns an error.
- Metric calculations and date/week boundaries remain correct.

## System Test Checklist

1. Create a profile and sign out, then sign back in.
2. Save routine and goal settings.
3. Add, edit, and delete sleep, workout, and hydration entries.
4. Confirm a second profile cannot see the first profile's logs.
5. Enter valid and invalid meal details and verify validation.
6. Create a basket with each meal-calorie target.
7. Generate with a valid API key and verify the AI response.
8. Remove the API key or disconnect network access and verify the fallback description.
9. Refresh the application and confirm persisted wellness records remain available.
