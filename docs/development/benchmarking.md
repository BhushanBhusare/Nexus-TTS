# Benchmarking Framework

## Overview
Phase 8 introduces an independent, unobtrusive `BenchmarkTracker` that collects detailed metrics for every synthesis request without polluting the core TTS pipeline logic.

## Collected Metrics
The tracker captures the following crucial metrics:
- **Time To First Audio (TTFA)**: Time elapsed from the request's start to the first chunk generated (measured in ms).
- **Total Rendering Time**: The total time taken to generate all chunks and execute processors.
- **Processor Overhead**: The execution time spent strictly inside the DSP/Processor Pipeline.
- **Resource Usage**: Snapshot of CPU and Memory consumption at the start and end of processing (using `psutil` if available).

## Saving Reports
By default, benchmarking is controlled via `TTSConfig`:
```python
enable_benchmarks: bool = True
benchmark_report_dir: str = "reports/benchmarks"
```
When enabled, metrics are periodically dumped to JSON files in the `benchmark_report_dir`. These JSON files can be safely scraped and analyzed by external visualization tools or regression frameworks.
