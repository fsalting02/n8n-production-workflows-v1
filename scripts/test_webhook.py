#!/usr/bin/env python3
"""
n8n Workflow Testing Utility

Quick script to test n8n webhooks with various payloads.
Usage: python test_webhook.py --workflow lead-enrichment --test high-quality
"""

import argparse
import json
import requests
import time
from typing import Dict, Any

# Test payloads for different scenarios
TEST_PAYLOADS = {
    "lead-enrichment": {
        "minimal": {
            "name": "Test User",
            "email": "test@example.com",
            "company": "Test Corp"
        },
        "high-quality": {
            "name": "Sarah Chen",
            "email": "sarah.chen@techstartup.com",
            "company": "TechStartup Inc",
            "job_title": "VP of Engineering",
            "message": "We need automation for 1000+ support tickets per week. Budget approved.",
            "source": "website_form"
        },
        "low-quality": {
            "name": "John Smith",
            "email": "john@example.com",
            "company": "Generic Corp",
            "job_title": "Marketing Intern",
            "message": "Just browsing",
            "source": "cold_outreach"
        },
        "invalid-email": {
            "name": "Invalid Test",
            "email": "not-an-email",
            "company": "Test Corp"
        },
        "missing-fields": {
            "name": "Incomplete Lead",
            "company": "No Email Corp"
        }
    }
}

# Default n8n webhook endpoints
WEBHOOK_ENDPOINTS = {
    "lead-enrichment": "/webhook/lead-enrichment",
    "social-media-analyzer": "/webhook/social-media-report",
    "support-ticket-router": "/webhook/ticket-intake",
    "campaign-monitor": "/webhook/campaign-alert"
}


def test_webhook(
    base_url: str,
    workflow: str,
    test_case: str,
    headers: Dict[str, str] = None
) -> Dict[str, Any]:
    """
    Send a test payload to an n8n webhook.
    
    Args:
        base_url: n8n instance URL (e.g., https://your-n8n.app.n8n.cloud)
        workflow: Workflow name
        test_case: Test case name from TEST_PAYLOADS
        headers: Optional custom headers
        
    Returns:
        Response data and metrics
    """
    if workflow not in TEST_PAYLOADS:
        raise ValueError(f"Unknown workflow: {workflow}")
    
    if test_case not in TEST_PAYLOADS[workflow]:
        raise ValueError(f"Unknown test case: {test_case}")
    
    payload = TEST_PAYLOADS[workflow][test_case]
    endpoint = WEBHOOK_ENDPOINTS.get(workflow, f"/webhook/{workflow}")
    url = f"{base_url.rstrip('/')}{endpoint}"
    
    # Default headers
    default_headers = {
        "Content-Type": "application/json",
        "User-Agent": "n8n-test-script/1.0"
    }
    
    if headers:
        default_headers.update(headers)
    
    print(f"\n{'='*60}")
    print(f"Testing: {workflow} - {test_case}")
    print(f"URL: {url}")
    print(f"Payload: {json.dumps(payload, indent=2)}")
    print(f"{'='*60}\n")
    
    start_time = time.time()
    
    try:
        response = requests.post(
            url,
            json=payload,
            headers=default_headers,
            timeout=30
        )
        
        duration_ms = (time.time() - start_time) * 1000
        
        result = {
            "success": response.ok,
            "status_code": response.status_code,
            "duration_ms": round(duration_ms, 2),
            "response": response.json() if response.headers.get('content-type', '').startswith('application/json') else response.text
        }
        
        print(f"✅ Status: {response.status_code}")
        print(f"⏱️  Duration: {duration_ms:.2f}ms")
        print(f"📦 Response: {json.dumps(result['response'], indent=2)}")
        
        return result
        
    except requests.exceptions.Timeout:
        print("❌ Request timeout (>30s)")
        return {"success": False, "error": "timeout"}
        
    except requests.exceptions.ConnectionError as e:
        print(f"❌ Connection error: {e}")
        return {"success": False, "error": str(e)}
        
    except Exception as e:
        print(f"❌ Unexpected error: {e}")
        return {"success": False, "error": str(e)}


def load_test(
    base_url: str,
    workflow: str,
    test_case: str,
    num_requests: int = 10,
    delay_ms: int = 100
):
    """
    Run a simple load test.
    
    Args:
        base_url: n8n instance URL
        workflow: Workflow name
        test_case: Test case to use
        num_requests: Number of requests to send
        delay_ms: Delay between requests in milliseconds
    """
    print(f"\n🚀 Starting load test: {num_requests} requests with {delay_ms}ms delay\n")
    
    results = []
    start_time = time.time()
    
    for i in range(num_requests):
        print(f"Request {i+1}/{num_requests}...")
        result = test_webhook(base_url, workflow, test_case)
        results.append(result)
        
        if i < num_requests - 1:
            time.sleep(delay_ms / 1000)
    
    total_duration = time.time() - start_time
    
    # Calculate statistics
    successful = sum(1 for r in results if r.get("success"))
    failed = num_requests - successful
    success_rate = (successful / num_requests) * 100
    
    durations = [r.get("duration_ms", 0) for r in results if r.get("success")]
    avg_duration = sum(durations) / len(durations) if durations else 0
    min_duration = min(durations) if durations else 0
    max_duration = max(durations) if durations else 0
    
    print(f"\n{'='*60}")
    print(f"📊 LOAD TEST RESULTS")
    print(f"{'='*60}")
    print(f"Total Requests: {num_requests}")
    print(f"Successful: {successful}")
    print(f"Failed: {failed}")
    print(f"Success Rate: {success_rate:.1f}%")
    print(f"Total Duration: {total_duration:.2f}s")
    print(f"Requests/Second: {num_requests/total_duration:.2f}")
    print(f"\nResponse Times:")
    print(f"  Average: {avg_duration:.2f}ms")
    print(f"  Min: {min_duration:.2f}ms")
    print(f"  Max: {max_duration:.2f}ms")
    print(f"{'='*60}\n")


def main():
    parser = argparse.ArgumentParser(
        description="Test n8n webhooks with various payloads"
    )
    
    parser.add_argument(
        "--url",
        default="https://your-n8n-instance.app.n8n.cloud",
        help="n8n instance URL"
    )
    
    parser.add_argument(
        "--workflow",
        default="lead-enrichment",
        choices=list(TEST_PAYLOADS.keys()),
        help="Workflow to test"
    )
    
    parser.add_argument(
        "--test",
        default="minimal",
        help="Test case name (minimal, high-quality, etc.)"
    )
    
    parser.add_argument(
        "--load-test",
        action="store_true",
        help="Run load test instead of single request"
    )
    
    parser.add_argument(
        "--requests",
        type=int,
        default=10,
        help="Number of requests for load test"
    )
    
    parser.add_argument(
        "--delay",
        type=int,
        default=100,
        help="Delay between requests in ms"
    )
    
    parser.add_argument(
        "--header",
        action="append",
        help="Custom header in format 'Key: Value'"
    )
    
    args = parser.parse_args()
    
    # Parse custom headers
    custom_headers = {}
    if args.header:
        for header in args.header:
            key, value = header.split(":", 1)
            custom_headers[key.strip()] = value.strip()
    
    # Run test
    if args.load_test:
        load_test(
            args.url,
            args.workflow,
            args.test,
            args.requests,
            args.delay
        )
    else:
        test_webhook(
            args.url,
            args.workflow,
            args.test,
            custom_headers
        )


if __name__ == "__main__":
    main()
