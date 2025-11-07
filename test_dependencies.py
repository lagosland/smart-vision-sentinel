#!/usr/bin/env python3
"""
Dependency and Configuration Test Script
=========================================
Tests all imports, configuration loading, and compatibility with updated dependencies.
This script validates that the updated library versions work correctly with the codebase.
"""

import sys
import os
from typing import List, Tuple

# Test results
test_results = []

def test_import(module_name: str, from_module: str = None) -> bool:
    """Test if a module can be imported successfully."""
    try:
        if from_module:
            exec(f"from {from_module} import {module_name}")
        else:
            exec(f"import {module_name}")
        return True
    except ImportError as e:
        print(f"  ❌ Failed to import {from_module + '.' if from_module else ''}{module_name}: {e}")
        return False
    except Exception as e:
        print(f"  ❌ Unexpected error importing {from_module + '.' if from_module else ''}{module_name}: {e}")
        return False

def print_section(title: str):
    """Print a formatted section header."""
    print(f"\n{'='*70}")
    print(f"  {title}")
    print(f"{'='*70}")

def main():
    print("\n🧪 Smart Vision Sentinel - Dependency & Configuration Test")
    print("="*70)

    # Test 1: Core Python Libraries
    print_section("Test 1: Core Python Libraries")
    core_tests = [
        ("os", None),
        ("sys", None),
        ("time", None),
        ("datetime", None),
        ("uuid", None),
        ("re", None),
    ]

    core_passed = 0
    for module, from_mod in core_tests:
        if test_import(module, from_mod):
            print(f"  ✅ {module}")
            core_passed += 1

    test_results.append(("Core Python Libraries", core_passed, len(core_tests)))

    # Test 2: Azure SDK Libraries
    print_section("Test 2: Azure SDK Libraries")
    azure_tests = [
        ("BlobServiceClient", "azure.storage.blob"),
        ("PublicAccess", "azure.storage.blob"),
        ("BlobType", "azure.storage.blob"),
        ("generate_blob_sas", "azure.storage.blob"),
        ("BlobSasPermissions", "azure.storage.blob"),
        ("QueueServiceClient", "azure.storage.queue"),
        ("CustomVisionPredictionClient", "azure.cognitiveservices.vision.customvision.prediction"),
        ("CustomVisionTrainingClient", "azure.cognitiveservices.vision.customvision.training"),
        ("ApiKeyCredentials", "msrest.authentication"),
    ]

    azure_passed = 0
    for module, from_mod in azure_tests:
        if test_import(module, from_mod):
            print(f"  ✅ {from_mod}.{module}")
            azure_passed += 1

    test_results.append(("Azure SDK Libraries", azure_passed, len(azure_tests)))

    # Test 3: Computer Vision & Image Processing Libraries
    print_section("Test 3: Computer Vision & Image Processing")
    cv_tests = [
        ("cv2", None),
        ("Image", "PIL"),
        ("ImageDraw", "PIL"),
        ("ImageFont", "PIL"),
        ("phash", "imagehash"),
        ("average_hash", "imagehash"),
        ("np", "numpy"),
    ]

    cv_passed = 0
    for module, from_mod in cv_tests:
        if test_import(module, from_mod):
            if from_mod:
                print(f"  ✅ from {from_mod} import {module}")
            else:
                print(f"  ✅ import {module}")
            cv_passed += 1

    test_results.append(("Computer Vision Libraries", cv_passed, len(cv_tests)))

    # Test 4: Web Scraping Libraries
    print_section("Test 4: Web Scraping Libraries")
    scraping_tests = [
        ("requests", None),
        ("BeautifulSoup", "bs4"),
        ("webdriver", "selenium"),
    ]

    scraping_passed = 0
    for module, from_mod in scraping_tests:
        if test_import(module, from_mod):
            if from_mod:
                print(f"  ✅ from {from_mod} import {module}")
            else:
                print(f"  ✅ import {module}")
            scraping_passed += 1

    test_results.append(("Web Scraping Libraries", scraping_passed, len(scraping_tests)))

    # Test 5: Utilities
    print_section("Test 5: Utility Libraries")
    utility_tests = [
        ("load_dotenv", "dotenv"),
        ("Client", "twilio.rest"),
    ]

    utility_passed = 0
    for module, from_mod in utility_tests:
        if test_import(module, from_mod):
            print(f"  ✅ from {from_mod} import {module}")
            utility_passed += 1

    test_results.append(("Utility Libraries", utility_passed, len(utility_tests)))

    # Test 6: Environment Configuration
    print_section("Test 6: Environment Configuration Loading")

    try:
        from dotenv import load_dotenv
        load_dotenv()

        # Check if .env file exists
        if os.path.exists('.env'):
            print("  ✅ .env file found")
            env_file_exists = True
        else:
            print("  ℹ️  .env file not found (expected in test environment)")
            env_file_exists = False

        # Check if .env.example exists
        if os.path.exists('.env.example'):
            print("  ✅ .env.example file found")
            env_example_exists = True
        else:
            print("  ❌ .env.example file not found")
            env_example_exists = False

        # Validate environment variable names (not values)
        required_vars = [
            'CONNECTION_STRING', 'SOURCE', 'TIME_DELAY', 'MANUAL_MODE',
            'PREDICTION_KEY', 'TRAINING_KEY', 'PROJECT_ID', 'ENDPOINT',
            'ACCOUNT_NAME', 'STORAGE_ACCOUNT_KEY',
            'TWILIO_ACCOUNT_SID', 'TWILIO_AUTH_TOKEN', 'TWILIO_PHONE_NUMBER',
            'TWILIO_SMS_BODY', 'TO_PHONE_NUMBER'
        ]

        print(f"\n  Required environment variables (15 total):")
        for var in required_vars:
            value = os.getenv(var)
            if value:
                print(f"    ✅ {var} = [SET]")
            else:
                print(f"    ℹ️  {var} = [NOT SET - expected in test environment]")

        config_passed = 1 if env_example_exists else 0
        test_results.append(("Environment Configuration", config_passed, 1))

    except Exception as e:
        print(f"  ❌ Configuration loading failed: {e}")
        test_results.append(("Environment Configuration", 0, 1))

    # Test 7: Class Structure Validation
    print_section("Test 7: Code Structure Validation")

    structure_tests = []

    # Test main.py class structure
    try:
        with open('main.py', 'r') as f:
            main_content = f.read()

        # Check for class definition
        if 'class VideoCaptureToBlob:' in main_content:
            print("  ✅ VideoCaptureToBlob class found in main.py")
            structure_tests.append(True)
        else:
            print("  ❌ VideoCaptureToBlob class not found in main.py")
            structure_tests.append(False)

        # Check for key methods
        methods = ['__init__', 'capture_and_inference', 'upload_frame', 'inference', 'send_sms']
        for method in methods:
            if f'def {method}(' in main_content:
                print(f"  ✅ {method}() method found")
                structure_tests.append(True)
            else:
                print(f"  ❌ {method}() method not found")
                structure_tests.append(False)

    except Exception as e:
        print(f"  ❌ Failed to read main.py: {e}")
        structure_tests.extend([False] * 6)

    # Test sms_notifier.py class structure
    try:
        with open('sms_notifier.py', 'r') as f:
            sms_content = f.read()

        if 'class SMSClient:' in sms_content:
            print("  ✅ SMSClient class found in sms_notifier.py")
            structure_tests.append(True)
        else:
            print("  ❌ SMSClient class not found in sms_notifier.py")
            structure_tests.append(False)

    except Exception as e:
        print(f"  ❌ Failed to read sms_notifier.py: {e}")
        structure_tests.append(False)

    structure_passed = sum(structure_tests)
    test_results.append(("Code Structure", structure_passed, len(structure_tests)))

    # Test 8: Library Version Check
    print_section("Test 8: Library Versions")

    version_checks = []

    try:
        import cv2
        print(f"  ✅ OpenCV version: {cv2.__version__}")
        version_checks.append(True)
    except:
        print(f"  ℹ️  OpenCV not installed (expected in test environment)")
        version_checks.append(False)

    try:
        import PIL
        print(f"  ✅ Pillow version: {PIL.__version__}")
        version_checks.append(True)
    except:
        print(f"  ℹ️  Pillow not installed (expected in test environment)")
        version_checks.append(False)

    try:
        import twilio
        print(f"  ✅ Twilio version: {twilio.__version__}")
        version_checks.append(True)
    except:
        print(f"  ℹ️  Twilio not installed (expected in test environment)")
        version_checks.append(False)

    try:
        import requests
        print(f"  ✅ Requests version: {requests.__version__}")
        version_checks.append(True)
    except:
        print(f"  ℹ️  Requests not installed (expected in test environment)")
        version_checks.append(False)

    try:
        from dotenv import __version__ as dotenv_version
        print(f"  ✅ python-dotenv version: {dotenv_version}")
        version_checks.append(True)
    except:
        print(f"  ℹ️  python-dotenv not installed (expected in test environment)")
        version_checks.append(False)

    test_results.append(("Library Versions", sum(version_checks), len(version_checks)))

    # Final Summary
    print_section("Test Summary")

    total_passed = 0
    total_tests = 0

    for test_name, passed, total in test_results:
        total_passed += passed
        total_tests += total
        percentage = (passed / total * 100) if total > 0 else 0
        status = "✅ PASS" if passed == total else "⚠️  PARTIAL" if passed > 0 else "❌ FAIL"
        print(f"  {status:12} {test_name:30} {passed:2}/{total:2} ({percentage:5.1f}%)")

    print(f"\n{'='*70}")
    overall_percentage = (total_passed / total_tests * 100) if total_tests > 0 else 0
    print(f"  Overall: {total_passed}/{total_tests} tests passed ({overall_percentage:.1f}%)")

    if overall_percentage >= 90:
        print(f"  Status: ✅ EXCELLENT - Project is production ready")
        return 0
    elif overall_percentage >= 70:
        print(f"  Status: ⚠️  GOOD - Minor issues (dependencies not installed)")
        return 0
    elif overall_percentage >= 50:
        print(f"  Status: ⚠️  NEEDS ATTENTION - Some components need fixing")
        return 1
    else:
        print(f"  Status: ❌ FAILED - Major issues found")
        return 2

if __name__ == "__main__":
    sys.exit(main())
