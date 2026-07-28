# 09. Regression System

The Nexus Regression Testing Framework (implemented in Phase 1) ensures deterministic behavior across the entire text-processing pipeline. It validates that pipeline evolution (e.g., adding a new backend framework or NLP rule) does not break existing normalization behaviors.

## Structure and Organization
- **Runner**: `tests/regression_runner.py` is the execution engine.
- **Data**: Test cases are authored in YAML format under `tests/categories/`.
- **Reports**: Outputs a summary and a detailed JSON report to `tests/reports/`.

## Categories
Tests are strictly grouped by semantic categories (one YAML file per category):
- `abbreviations.yaml`
- `apostrophes.yaml`
- `currency.yaml`
- `dates.yaml`, `times.yaml`
- `scientific.yaml`, `ratios.yaml`, `powers.yaml`, `units.yaml`
- `emotion.yaml`, `prosody.yaml`
- `adapter_capabilities.yaml`, `adapter_registry.yaml`, `adapter_degradation.yaml`

## Naming Conventions
Test IDs must be stable, unique, and sequential. They follow the format `[CATEGORY_SHORT_CODE]_[XXX]`.
- Example: `ABBR_001`, `DATE_012`, `ADAPT_REG_001`.
This stability allows developers to track regressions across git commits reliably.

## Execution
Run the regression suite from the project root:
```bash
python tests/regression_runner.py
```
The runner will instantiate the `TTSPipeline` once and stream all test inputs through it, comparing the final `process(text)` string output to the `expected_output`. 

## Coverage
The current regression inventory boasts **247 test cases** with a **100% pass rate**. It covers over 35 distinct semantic categories.

## Testing Philosophy
1. **Never test audio output.** Acoustic synthesis is non-deterministic and slow. Regression testing must be text-in, text-out.
2. **Deterministic.** The Priority Engine was built specifically because regression tests were sporadically failing due to regex dict iteration order. The test suite enforces determinism.
3. **No Mocks (mostly).** The pipeline is tested fully end-to-end exactly as it runs in production. Mocking is only used for `BaseBackendAdapter` validations.
