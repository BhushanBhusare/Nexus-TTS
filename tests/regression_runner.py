import os
import sys
import yaml
import time
import json
import argparse
from colorama import init, Fore, Style
sys.path.append(os.path.abspath(os.path.join(os.path.dirname(__file__), '..')))
from nexus_tts.pipeline import TTSPipeline

init(autoreset=True)

def validate_yaml_files(categories_dir, yaml_files):
    seen_ids = set()
    all_tests = {}
    
    for yaml_file in yaml_files:
        file_path = os.path.join(categories_dir, yaml_file)
        with open(file_path, 'r', encoding='utf-8') as f:
            try:
                tests = yaml.safe_load(f)
            except yaml.YAMLError as exc:
                print(f"{Fore.RED}Validation Error: Invalid YAML format in {yaml_file}: {exc}{Style.RESET_ALL}")
                sys.exit(1)
        
        if tests is None:
            tests = []
            
        if not isinstance(tests, list):
            print(f"{Fore.RED}Validation Error: {yaml_file} must contain a list of test cases.{Style.RESET_ALL}")
            sys.exit(1)
            
        for idx, test in enumerate(tests):
            if not isinstance(test, dict):
                print(f"{Fore.RED}Validation Error: Test at index {idx} in {yaml_file} is not a dictionary.{Style.RESET_ALL}")
                sys.exit(1)
                
            required_fields = ['id', 'description', 'input', 'expected_output']
            for field in required_fields:
                if field not in test:
                    print(f"{Fore.RED}Validation Error: Missing required field '{field}' in {yaml_file} at index {idx}.{Style.RESET_ALL}")
                    sys.exit(1)
                    
            test_id = test['id']
            if not test_id:
                print(f"{Fore.RED}Validation Error: Empty 'id' in {yaml_file} at index {idx}.{Style.RESET_ALL}")
                sys.exit(1)
                
            if test_id in seen_ids:
                print(f"{Fore.RED}Validation Error: Duplicate test ID '{test_id}' found in {yaml_file}.{Style.RESET_ALL}")
                sys.exit(1)
            seen_ids.add(test_id)
            
            if not isinstance(test['input'], str) or test['input'].strip() == "":
                print(f"{Fore.RED}Validation Error: Empty 'input' for test '{test_id}' in {yaml_file}.{Style.RESET_ALL}")
                sys.exit(1)
                
            if not isinstance(test['expected_output'], str) or test['expected_output'].strip() == "":
                print(f"{Fore.RED}Validation Error: Empty 'expected_output' for test '{test_id}' in {yaml_file}.{Style.RESET_ALL}")
                sys.exit(1)
                
        all_tests[yaml_file] = tests
        
    return all_tests

def main():
    parser = argparse.ArgumentParser(description="Nexus TTS Regression Runner")
    parser.add_argument("--tag", type=str, help="Filter tests by a specific tag", default=None)
    args = parser.parse_args()
    
    categories_dir = os.path.join(os.path.dirname(__file__), 'categories')
    if not os.path.exists(categories_dir):
        print(f"{Fore.RED}Error: Categories directory not found at {categories_dir}{Style.RESET_ALL}")
        sys.exit(1)

    yaml_files = sorted([f for f in os.listdir(categories_dir) if f.endswith('.yaml')])
    if not yaml_files:
        print(f"{Fore.YELLOW}No YAML test files found in {categories_dir}.{Style.RESET_ALL}")
        sys.exit(0)

    print("Validating test files...")
    all_tests = validate_yaml_files(categories_dir, yaml_files)
    print(f"{Fore.GREEN}Validation passed.{Style.RESET_ALL}")

    print(f"Initializing TTS Pipeline for testing...")
    pipeline = TTSPipeline(debug=False)
    
    total_tests = 0
    passed_tests = 0
    failed_tests = 0
    failures = []
    
    category_stats = {}
    
    start_time = time.time()
    
    print("\nRunning tests...")
    for yaml_file, tests in all_tests.items():
        category_name = yaml_file.replace('.yaml', '').capitalize()
        category_stats[category_name] = {'total': 0, 'passed': 0, 'failed': 0}
        
        for test in tests:
            if args.tag:
                tags = test.get('tags', [])
                if not isinstance(tags, list):
                    tags = []
                if args.tag not in tags:
                    continue # Skip this test
                    
            total_tests += 1
            category_stats[category_name]['total'] += 1
            
            test_id = test['id']
            input_text = test['input']
            expected = test['expected_output']
            
            actual = pipeline.process(input_text)
            
            if actual == expected:
                passed_tests += 1
                category_stats[category_name]['passed'] += 1
                print(f"{Fore.GREEN}[PASS] {test_id}{Style.RESET_ALL}")
            else:
                failed_tests += 1
                category_stats[category_name]['failed'] += 1
                print(f"{Fore.RED}[FAIL] {test_id}{Style.RESET_ALL}")
                failures.append({
                    'category': yaml_file,
                    'id': test_id,
                    'input': input_text,
                    'expected': expected,
                    'actual': actual
                })

    end_time = time.time()
    total_time = end_time - start_time
    avg_time = total_time / total_tests if total_tests > 0 else 0
    accuracy = (passed_tests / total_tests * 100) if total_tests > 0 else 0

    print("\n==================================================")
    print("Coverage Summary")
    print("==================================================")
    print(f"{'Category'.ljust(20)} {'Tests'.ljust(8)} {'Passed'.ljust(8)} {'Failed'}")
    print("-" * 50)
    for cat_name, stats in category_stats.items():
        if stats['total'] > 0:
            print(f"{cat_name.ljust(20)} {str(stats['total']).ljust(8)} {str(stats['passed']).ljust(8)} {stats['failed']}")

    print("\n==================================================")
    print("Regression Test Report")
    print("==================================================")
    print(f"Total Tests : {total_tests}")
    print(f"Passed      : {passed_tests}")
    print(f"Failed      : {failed_tests}")
    print(f"Accuracy    : {accuracy:.2f}%")
    print(f"Total Time  : {total_time:.3f} seconds")
    print(f"Avg Time/Test: {avg_time:.4f} seconds")

    # JSON Report Generation
    reports_dir = os.path.join(os.path.dirname(__file__), 'reports')
    os.makedirs(reports_dir, exist_ok=True)
    report_data = {
        'execution_time': total_time,
        'average_time': avg_time,
        'total_tests': total_tests,
        'passed': passed_tests,
        'failed': failed_tests,
        'accuracy': accuracy,
        'category_summary': category_stats,
        'failures': failures
    }
    report_path = os.path.join(reports_dir, 'latest_report.json')
    with open(report_path, 'w', encoding='utf-8') as f:
        json.dump(report_data, f, indent=4)
        
    print(f"\nJSON report generated at: {report_path}")

    if failed_tests > 0:
        print("\n--- Failed Tests ---")
        for fail in failures:
            print(f"Category : {fail['category']}")
            print(f"Test ID  : {fail['id']}")
            print(f"Input    : {fail['input']}")
            print(f"Expected : {fail['expected']}")
            print(f"Actual   : {fail['actual']}")
            print("-" * 50)
        sys.exit(1)
    else:
        sys.exit(0)

if __name__ == "__main__":
    main()
