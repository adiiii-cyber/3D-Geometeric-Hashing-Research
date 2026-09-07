import trimesh
import open3d as o3d
import numpy as np
from scipy.special import sph_harm
import hashlib
import warnings

# Suppress scipy warnings to keep your terminal output clean
warnings.filterwarnings("ignore", category=DeprecationWarning)

def get_spherical_coordinates(points):
    x = points[:, 0]
    y = points[:, 1]
    z = points[:, 2]
    
    # Calculate radius
    r = np.sqrt(x**2 + y**2 + z**2)
    # Theta: Polar angle from Z axis [0, pi]
    theta = np.arccos(z / (r + 1e-9))
    # Phi: Azimuthal angle from X axis [-pi, pi]
    phi = np.arctan2(y, x)
    
    return r, theta, phi

def generate_3d_hash(file_path):
    try:
        # 1. Load the CAD model
        loaded_data = trimesh.load(file_path)
        if isinstance(loaded_data, trimesh.Scene):
            mesh = loaded_data.geometry[list(loaded_data.geometry.keys())[0]]
        else:
            mesh = loaded_data
            
        # 2. Deterministic Surface Sampling
        # Setting a fixed seed guarantees the exact same points are picked every time
        np.random.seed(42)
        # Increased density to 25,000 to ensure a flawless geometric wrap
        points, _ = trimesh.sample.sample_surface(mesh, 25000)
        
        pcd = o3d.geometry.PointCloud()
        pcd.points = o3d.utility.Vector3dVector(points)
        
        # 3. Geometric Normalization (Translation & Scale Invariant)
        center = pcd.get_center()
        pcd.translate(-center)
        
        np_points = np.asarray(pcd.points)
        max_radius = np.max(np.linalg.norm(np_points, axis=1))
        np_points = np_points / (max_radius + 1e-9)
        
        # 4. Convert Cartesian (x,y,z) to Spherical (r, theta, phi)
        r, theta, phi = get_spherical_coordinates(np_points)
        
        # 5. Compute Spherical Harmonic Energy
        degree_l = 2 
        energy = 0.0
        
        for m in range(-degree_l, degree_l + 1):
            harmonics = sph_harm(m, degree_l, phi, theta)
            coefficient = np.sum(r * harmonics) / len(r)
            energy += np.abs(coefficient)**2
            
        # 6. Quantize the Hash Invariant
        # Integer division absorbs any lingering 10th-decimal noise 
        stable_energy = round(energy * 1000,1)
        
        kv_string = f"SHP_0{{E2:{stable_energy}}}"
        print(f"DEBUG - Model: {file_path[-15:]} | String: {kv_string}")
        
        final_hash = hashlib.sha256(kv_string.encode()).hexdigest()
        return final_hash
        
    except Exception as e:
        print(f"Error processing {file_path}: {e}")
        return None