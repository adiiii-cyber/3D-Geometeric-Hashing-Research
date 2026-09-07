import trimesh
import numpy as np
import time
import os
from gear_auth import generate_3d_hash

def apply_random_invariants(mesh):
    """Applies Build-Plate Invariants (Z-Rotation + Translation + Uniform Scaling)"""
    transformed_mesh = mesh.copy()
    
    # Random Uniform Scale
    scale = np.random.uniform(0.5, 5.0)
    transformed_mesh.apply_scale(scale)
    
    # 3D Translation (moving it anywhere on the bed)
    translation = np.random.uniform(-100, 100, 3)
    
    # ONLY rotate on Z to simulate a part randomly placed on a manufacturing bed
    z_angle = np.random.uniform(0, 2 * np.pi) 
    transform_matrix = trimesh.transformations.euler_matrix(0, 0, z_angle)
    transform_matrix[:3, 3] = translation 
    
    transformed_mesh.apply_transform(transform_matrix)
    return transformed_mesh

def apply_structural_tampering(mesh):
    """Simulates physical manufacturing defects (Non-uniform scaling/shearing)"""
    tampered_mesh = mesh.copy()
    
    # Stretch ONLY the X-axis by 5%
    stretch_matrix = np.eye(4)
    stretch_matrix[0, 0] = 1.20
    tampered_mesh.apply_transform(stretch_matrix)
    
    return tampered_mesh

def run_local_benchmark(folder_path):
    print(f"Scanning folder: {folder_path}...\n")
    
    # Find all CAD files in the folder
    files = [f for f in os.listdir(folder_path) if f.endswith(('.stl', '.step', '.STL', '.STEP'))]
    
    if not files:
        print(f"Error: No .stl or .step files found in {folder_path}!")
        return

    invariance_passes = 0
    tamper_detections = 0
    total_processed = 0
    
    for file in files:
        file_path = os.path.join(folder_path, file)
        
        try:
            # 1. BASELINE HASH
            start_time = time.time()
            baseline_hash = generate_3d_hash(file_path)
            exec_time = time.time() - start_time
            
            if baseline_hash is None:
                print(f"Skipped {file}: Could not generate valid hash.")
                continue
                
            total_processed += 1
            mesh = trimesh.load(file_path) # Load mesh for the transformations
            
            # 2. INVARIANCE TEST
            invariant_mesh = apply_random_invariants(mesh)
            
            # Save temporary file to pass to backend (since backend expects a file path)
            temp_inv_path = "temp_invariant.stl"
            invariant_mesh.export(temp_inv_path)
            invariant_hash = generate_3d_hash(temp_inv_path)
            
            if baseline_hash == invariant_hash:
                invariance_passes += 1
                
            # 3. TAMPER TEST
            tampered_mesh = apply_structural_tampering(mesh)
            
            temp_tamp_path = "temp_tampered.stl"
            tampered_mesh.export(temp_tamp_path)
            tampered_hash = generate_3d_hash(temp_tamp_path)
            
            if baseline_hash != tampered_hash:
                tamper_detections += 1
                
            print(f"Processed: {file} | Latency: {exec_time:.4f}s")
            
        except Exception as e:
            print(f"Error on {file}: {e}")
            
    # Cleanup temporary files
    if os.path.exists("temp_invariant.stl"): os.remove("temp_invariant.stl")
    if os.path.exists("temp_tampered.stl"): os.remove("temp_tampered.stl")

    print("\n" + "="*45)
    print("EMPIRICAL RESULTS FOR SECTION V:")
    if total_processed > 0:
        print(f"True Positive Rate (Invariance): {invariance_passes}/{total_processed}")
        print(f"True Negative Rate (Tamper Detection): {tamper_detections}/{total_processed}")
    print("="*45)

if __name__ == "__main__":
    # Point the script to the testmodels folder
    run_local_benchmark("./testmodels")