# import streamlit as st
# import sqlite3
# import hashlib
# import trimesh
# import numpy as np
# from sklearn.cluster import DBSCAN
# import tempfile
# import os

# # --- Database Verification Function ---
# def verify_hash_in_db(generated_hash):
#     try:
#         conn = sqlite3.connect('gear_vault.db')
#         cursor = conn.cursor()
#         cursor.execute("SELECT part_name FROM authorized_gears WHERE expected_hash = ?", (generated_hash,))
#         result = cursor.fetchone()
#         conn.close()
#         return result
#     except:
#         return None

# # --- Main UI ---
# st.set_page_config(page_title="Gear-Auth PUF Verifier", layout="centered")
# st.title("🛡️ Cyber-Physical Part Authentication")
# st.write("Upload your .STEP file to verify its structural integrity.")

# # Accept STEP files now!
# uploaded_file = st.file_uploader("Upload CAD File", type=["step", "stp"])

# if uploaded_file is not None:
#     st.info("Processing Geometry...")
    
#     # 1. Save uploaded file to a temporary file so Trimesh can read it as a STEP
#     with tempfile.NamedTemporaryFile(delete=False, suffix=".step") as tmp:
#         tmp.write(uploaded_file.getvalue())
#         tmp_path = tmp.name

#     try:
#         # 2. Load and Center (Using YOUR exact original code)
#         scene = trimesh.load(tmp_path)
        
#         # Handle scene vs mesh (Your line 8 logic)
#         if isinstance(scene, trimesh.Scene):
#             mesh = scene.geometry[list(scene.geometry.keys())[0]]
#         else:
#             mesh = scene
            
#         mesh.vertices -= mesh.center_mass
        
#         # 3. Slice
#         slice_2d = mesh.section(plane_origin=[0, 0, 0], plane_normal=[0, 0, 1])
        
#         if slice_2d:
#             # 4. Extract points (Using YOUR exact original code)
#             flat_pts = []
#             for entity in slice_2d.entities:
#                 for node in entity.nodes:
#                     v = slice_2d.vertices[node]
#                     x = float(v[0]) if not isinstance(v[0], np.ndarray) else float(v[0][0])
#                     y = float(v[1]) if not isinstance(v[1], np.ndarray) else float(v[1][0])
#                     flat_pts.append([x, y])          
            
#             points = np.array(flat_pts)
            
#             # 5. Cluster (Using YOUR exact original hyperparameters)
#             clustering = DBSCAN(eps=0.00016659, min_samples=40).fit(points) 
#             tooth_count = len(set(clustering.labels_)) - (1 if -1 in clustering.labels_ else 0)
            
#             # 6. Final Cryptographic Hash (Using YOUR exact KV String logic)
#             kv_string = f"RAD_0{{PNT:{tooth_count}}}"
#             final_hash = hashlib.sha256(kv_string.encode()).hexdigest()
            
#             # --- UI DISPLAY ---
#             st.subheader("Analysis Results")
#             col1, col2 = st.columns(2)
#             col1.metric("Structural Invariants Detected", f"{tooth_count} Teeth")
#             col2.write(f"**Generated Hash:**\n`{final_hash[:15]}...`")
            
#             # 7. Database Verification
#             st.divider()
#             match = verify_hash_in_db(final_hash)
            
#             if match:
#                 st.success(f"✅ AUTHENTICATION PASSED. Part verified as: {match[0]}")
#             else:
#                 st.error("🚨 AUTHENTICATION FAILED. Hash does not match any authorized parts in the vault.")
#         else:
#             st.error("Could not generate 2D slice.")
            
#     finally:
#         # Clean up the temporary file
#         os.remove(tmp_path)
import streamlit as st
import sqlite3
import hashlib
import trimesh
import numpy as np
from sklearn.cluster import DBSCAN
import tempfile
import os


def calculate_dynamic_eps(mesh, k=0.0001):
    """
    Dynamically calculates the DBSCAN epsilon (search radius) 
    based on the total spatial volume of the 3D mesh.
    """
    extents = mesh.extents
    diagonal_length = np.linalg.norm(extents)
    dynamic_eps = diagonal_length * k
    st.write(f"Debug Info: dynamic_eps is {dynamic_eps}")
    return dynamic_eps

# --- Database Verification Function ---
def verify_hash_in_db(generated_hash):
    try:
        conn = sqlite3.connect('gear_vault.db')
        cursor = conn.cursor()
        cursor.execute("SELECT part_name FROM authorized_gears WHERE expected_hash = ?", (generated_hash,))
        result = cursor.fetchone()
        conn.close()
        return result
    except Exception as e:
        print(f"DB error: {e}")
        return None

# --- Main UI ---
st.set_page_config(page_title="Gear-Auth PUF Verifier", layout="centered")
st.title("🛡️ Cyber-Physical Part Authentication")
st.write("Upload your .STEP file to verify its structural integrity.")

uploaded_file = st.file_uploader("Upload CAD File", type=["step", "stp"])

if uploaded_file is not None:
    st.info("Processing Geometry...")
    
    with tempfile.NamedTemporaryFile(delete=False, suffix=".step") as tmp:
        tmp.write(uploaded_file.getvalue())
        tmp_path = tmp.name

    try:
        scene = trimesh.load(tmp_path)
        
        if isinstance(scene, trimesh.Scene):
            mesh = scene.geometry[list(scene.geometry.keys())[0]]
        else:
            mesh = scene
            
        mesh.vertices -= mesh.center_mass
       
        slice_2d = mesh.section(plane_origin=[0, 0, 0], plane_normal=[0, 0, 1])
        
        if slice_2d:
            flat_pts = []
            for entity in slice_2d.entities:
                for node in entity.nodes:
                    v = slice_2d.vertices[node]
                    x = float(v[0]) if not isinstance(v[0], np.ndarray) else float(v[0][0])
                    y = float(v[1]) if not isinstance(v[1], np.ndarray) else float(v[1][0])
                    flat_pts.append([x, y])          
            
            points = np.array(flat_pts)
            
            # 4.5 Calculate Dynamic Epsilon (Bounding Box Method)
            slice_dimensions = np.ptp(points, axis=0) 
            slice_diagonal = np.linalg.norm(slice_dimensions)
            k = 0.007
            dynamic_eps = slice_diagonal * k
            st.write(f"Debug info : dynamic eps is {dynamic_eps}")

            # 5. Cluster
            clustering = DBSCAN(eps=dynamic_eps, min_samples=40).fit(points)
            tooth_count = len(set(clustering.labels_)) - (1 if -1 in clustering.labels_ else 0)
                    
            # 6. Final Cryptographic Hash
            kv_string = f"RAD_0{{PNT:{tooth_count}}}"
            final_hash = hashlib.sha256(kv_string.encode()).hexdigest()
                    
            # --- UI DISPLAY ---
            st.subheader("Analysis Results")
            col1, col2 = st.columns(2)
            col1.metric("Structural Invariants Detected", f"{tooth_count} Teeth")
            col2.write(f"**Generated Hash:**\n`{final_hash[:15]}...`")
                    
            # 7. Database Verification
            st.divider()
            match = verify_hash_in_db(final_hash)
                    
            if match:
                st.success(f"✅ AUTHENTICATION PASSED. Part verified as: {match[0]}")
            else:
                st.error("🚨 AUTHENTICATION FAILED. Hash does not match any authorized parts in the vault.")
        else:
            st.error("Could not generate 2D slice.")

    except Exception as e:
        st.error(f"An error occurred during analysis : {e}")        
    finally:
        os.remove(tmp_path)


            