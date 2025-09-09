#!/usr/bin/env python3
"""
Synapse Agent System Verification Script
Tests backend functionality and UI integration
"""

import requests
import json
import sys
import time
from datetime import datetime

def test_server_connection():
    """Test if the Flask server is running"""
    try:
        response = requests.get('http://localhost:8000/', timeout=5)
        if response.status_code == 200:
            if 'Project Synapse' in response.text:
                print("✅ Server is running and serving HTML correctly")
                return True
            else:
                print("⚠️ Server running but unexpected content")
                return False
        else:
            print(f"❌ Server returned status {response.status_code}")
            return False
    except requests.exceptions.RequestException as e:
        print(f"❌ Cannot connect to server: {e}")
        return False

def test_scenario_execution(scenario, priority="normal"):
    """Test scenario execution through API"""
    try:
        payload = {
            "scenario": scenario,
            "priority": priority,
            "verbose": True,
            "demo_mode": True
        }
        
        print(f"🧪 Testing scenario: {scenario}")
        start_time = time.time()
        
        response = requests.post(
            'http://localhost:8000/run',
            headers={'Content-Type': 'application/json'},
            json=payload,
            timeout=30
        )
        
        execution_time = time.time() - start_time
        
        if response.status_code == 200:
            data = response.json()
            
            # Validate response structure
            required_fields = ['success', 'scenario', 'iterations', 'reasoning_chain', 'clean_output']
            missing_fields = [field for field in required_fields if field not in data]
            
            if missing_fields:
                print(f"⚠️ Response missing fields: {missing_fields}")
                return False
            
            print(f"✅ Scenario executed successfully in {execution_time:.1f}s")
            print(f"   - Iterations: {data['iterations']}")
            print(f"   - Reasoning steps: {len(data['reasoning_chain'])}")
            print(f"   - Duration: {data.get('execution_duration', 'N/A')}")
            return True
        else:
            print(f"❌ Scenario failed: HTTP {response.status_code}")
            try:
                error_data = response.json()
                print(f"   Error: {error_data.get('error', 'Unknown error')}")
            except:
                print(f"   Raw response: {response.text[:200]}")
            return False
            
    except requests.exceptions.RequestException as e:
        print(f"❌ Network error: {e}")
        return False
    except Exception as e:
        print(f"❌ Unexpected error: {e}")
        return False

def test_error_handling():
    """Test error handling with invalid scenario"""
    try:
        payload = {"scenario": "invalid_scenario_test"}
        
        response = requests.post(
            'http://localhost:8000/run',
            headers={'Content-Type': 'application/json'},
            json=payload,
            timeout=10
        )
        
        if response.status_code == 400:
            data = response.json()
            if 'error' in data and 'Invalid' in data['error']:
                print("✅ Error handling works correctly")
                return True
            else:
                print("⚠️ Error response format unexpected")
                return False
        else:
            print(f"❌ Expected 400 status, got {response.status_code}")
            return False
            
    except Exception as e:
        print(f"❌ Error handling test failed: {e}")
        return False

def verify_ui_files():
    """Verify UI files exist and have content"""
    import os
    
    files_to_check = [
        ('templates/index.html', 'HTML template'),
        ('static/style.css', 'CSS styles'),
        ('static/script.js', 'JavaScript'),
    ]
    
    all_good = True
    for file_path, description in files_to_check:
        if os.path.exists(file_path):
            file_size = os.path.getsize(file_path)
            if file_size > 1000:  # Reasonable minimum size
                print(f"✅ {description}: {file_size:,} bytes")
            else:
                print(f"⚠️ {description}: only {file_size} bytes (seems small)")
                all_good = False
        else:
            print(f"❌ {description}: file not found")
            all_good = False
    
    return all_good

def main():
    """Run all verification tests"""
    print("🚀 Synapse Agent System Verification")
    print("=" * 50)
    print(f"Timestamp: {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}")
    print()
    
    tests_passed = 0
    total_tests = 0
    
    # Test 1: UI Files
    print("📁 Checking UI files...")
    total_tests += 1
    if verify_ui_files():
        tests_passed += 1
    print()
    
    # Test 2: Server Connection
    print("🌐 Testing server connection...")
    total_tests += 1
    if test_server_connection():
        tests_passed += 1
    print()
    
    # Test 3: Error Handling
    print("🛡️ Testing error handling...")
    total_tests += 1
    if test_error_handling():
        tests_passed += 1
    print()
    
    # Test 4-6: Scenario Execution
    scenarios = [
        ("restaurant_delay", "high"),
        ("packaging_dispute", "critical"), 
        ("recipient_unavailable", "normal")
    ]
    
    for scenario, priority in scenarios:
        total_tests += 1
        if test_scenario_execution(scenario, priority):
            tests_passed += 1
        print()
    
    # Summary
    print("📊 VERIFICATION SUMMARY")
    print("=" * 50)
    print(f"Tests passed: {tests_passed}/{total_tests}")
    
    if tests_passed == total_tests:
        print("🎉 ALL TESTS PASSED! System is fully functional.")
        print("\n🌟 Your Synapse Agent is ready for demo!")
        print("   Access it at: http://localhost:8000")
        return 0
    else:
        print(f"⚠️ {total_tests - tests_passed} test(s) failed. Please check the issues above.")
        return 1

if __name__ == "__main__":
    exit_code = main()
    sys.exit(exit_code)
