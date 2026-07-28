# Developer Guide

### Setup
```bash
pip install -r requirements-dev.txt
pip install -e .
```

### Running Tests
```bash
pytest tests/
```

### Pull Request Workflow
1. Fork and branch.
2. Ensure `pytest` passes 100%.
3. Add a benchmark if optimizing performance.
