import time
import hashlib
import random
import subprocess

# Make sure to import your actual 3D hashing logic here
# from gear_auth import generate_hash


def benchmark_hashes(iterations=1000):
    print(f"Starting benchmark for {iterations} iterations...")
    
    # Generate random 3D coordinates for testing
    test_data = [(random.uniform(-100, 100), random.uniform(-100, 100), random.uniform(-100, 100)) for _ in range(iterations)]
    
    # 1. Benchmark Standard SHA-256
    start_time_sha = time.time()
    for data_point in test_data:
        data_bytes = str(data_point).encode('utf-8')
        hashlib.sha256(data_bytes).hexdigest()
    sha_duration = time.time() - start_time_sha
    
    # 2. Benchmark Your 3D Geometric Hash
    # (Uncomment the section below once your import is set up)
    start_time = time.time()
    
    # This is INSIDE the loop
    for i in range(10):
        subprocess.run(["python", "gear_auth.py"])
        
    # These are OUTSIDE the loop (Notice how they align with the 'for' above)
    duration = time.time() - start_time
    total_duration = duration * 100
    
    
    
    # Output the results
    print("-" * 30)
    print(f"SHA-256 Time:          {sha_duration:.4f} seconds")
    print(f"Total duration is: {total_duration:.4f} seconds")
    print("-" * 30)

if __name__ == "__main__":
    benchmark_hashes(1000)