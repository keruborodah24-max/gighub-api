# tests/test_performance.py
import pytest
import time
from concurrent.futures import ThreadPoolExecutor, as_completed

def test_create_product_performance(client, auth_headers, benchmark):
    """Benchmark product creation performance."""
    product_data = {
        "name": "Performance Test Product",
        "description": "This is a test product for performance testing",
        "price": 99.99,
        "stock": 10
    }
    
    def create_product():
        return client.post("/products", json=product_data, headers=auth_headers)
    
    result = benchmark(create_product)
    
    print(f"\nPerformance Metrics:")
    print(f"Time per request: {benchmark.stats['mean']:.4f}s")
    print(f"Requests per second: {1/benchmark.stats['mean']:.2f}")

def test_api_load_multiple_requests(client, auth_headers):
    """Test API under load with multiple concurrent requests."""
    product_data = {
        "name": "Load Test Product",
        "description": "This is a load test product",
        "price": 19.99,
        "stock": 100
    }
    
    num_requests = 10  # Reduced for faster testing
    
    def make_request():
        return client.post("/products", json=product_data, headers=auth_headers)
    
    start_time = time.time()
    
    with ThreadPoolExecutor(max_workers=5) as executor:
        futures = [executor.submit(make_request) for _ in range(num_requests)]
        results = [f.result() for f in as_completed(futures)]
    
    end_time = time.time()
    total_time = end_time - start_time
    
    successful_requests = sum(1 for r in results if r.status_code == 201)
    failed_requests = len(results) - successful_requests
    
    print(f"\nLoad Test Results:")
    print(f"Total requests: {num_requests}")
    print(f"Successful: {successful_requests}")
    print(f"Failed: {failed_requests}")
    print(f"Total time: {total_time:.2f}s")
    print(f"Requests per second: {num_requests/total_time:.2f}")
    
    assert successful_requests > 0, "No requests succeeded"
    assert failed_requests < num_requests * 0.1, "Too many failures"