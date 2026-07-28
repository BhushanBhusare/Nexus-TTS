# Nexus TTS v10 Regression Testing Framework

Welcome to the automated regression testing framework for the Nexus TTS engine. This framework ensures that pipeline components handle semantic expansion, context detection, and emotion formatting predictably, preventing future changes from accidentally breaking past logic.

## Folder Structure

```
tests/
├── regression_runner.py  # Main test runner script
├── README.md             # This documentation file
└── categories/           # Directory containing all YAML test definitions
    ├── emails.yaml
    ├── versions.yaml
    ├── currency.yaml
    ...
```

## Creating New Tests

Tests are organized into categorical YAML files inside the `categories/` folder.
To create a new test, either append it to the appropriate existing YAML file, or create a new `.yaml` file. The framework will automatically detect and execute new `.yaml` files in alphabetical order.

## YAML Syntax

Every file must be a YAML array of independent test cases.
Each test case **MUST** contain four exact keys: `id`, `description`, `input`, and `expected_output`.

```yaml
- id: EMAIL_001
  description: Simple standard email address parsing
  input: "contact@nexus.com"
  expected_output: "contact at nexus dot com"

- id: EMAIL_002
  description: Email address with dots in local part
  input: "john.doe@company.co.uk"
  expected_output: "john dot doe at company dot co dot uk"
```

**Best Practices & Rules for Test Cases:**
1. **Stable IDs**: Use meaningful, unique, and **permanent** IDs (e.g. `EMAIL_001`). Once an ID is assigned, do not renumber it later.
2. **Independence**: Test only the final output of the `TTSPipeline` applied to the `input` string. Do not test intermediate logs.
3. **Escaping**: If your test involves quotes, commas, or special YAML characters, be sure to wrap the `input` and `expected_output` in double-quotes (`"..."`). Use `\n` for newlines if necessary.

## Execution

Ensure you have installed the development dependencies in your active Python environment:
```powershell
pip install -r requirements-dev.txt
```

Run the framework from the project root (where `tests/` is located):
```powershell
python tests/regression_runner.py
```

## Expected Output

The runner will scan, load, and execute every test alphabetically, printing live PASS/FAIL status directly to your terminal.

```
Running tests...
✓ EMAIL_001
✓ EMAIL_002
✗ PATH_007

==================================================
Regression Test Report
==================================================
Total Tests : 150
Passed      : 149
Failed      : 1
Accuracy    : 99.33%

--- Failed Tests ---
Category : paths.yaml
Test ID  : PATH_007
Input    : C:\Logs\Debug.txt
Expected : C drive, folder Logs, dot t x t file
Actual   : C drive, folder Logs, Debug dot t x t file
```

When all tests pass, the script exits with code `0`. If any test fails, it exits with code `1`, causing CI/CD pipelines to correctly trigger a failure.
