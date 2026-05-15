import trimesh
import numpy as np
from sklearn.cluster import DBSCAN
import hashlib
#load and centre
scene=trimesh.load(r'c:\Users\adity\Downloads\7880K29_Metal Gear - 20 Degree Pressure Angle (1).STEP')
#extract geometry
mesh=scene.geometry[list(scene.geometry.keys())[0]]
print(f"Total Faces:{len(mesh.faces)}")
#geometric normalization
mesh.vertices-=mesh.center_mass
print("Mesh has been centered for rotation-invariance.")
#slice
slice_2d=mesh.section(plane_origin=[0,0,0],plane_normal=[0,0,1])
if slice_2d:
    #extract points for clustering
 flat_pts = []
 for entity in slice_2d.entities:
  for node in entity.nodes:
    v = slice_2d.vertices[node]
    x = float(v[0]) if not isinstance(v[0], np.ndarray) else float(v[0][0])
    y = float(v[1]) if not isinstance(v[1], np.ndarray) else float(v[1][0])
    flat_pts.append([x, y])          
    
    # to  Convert the clean list to a NumPy array
 points = np.array(flat_pts)

    #  Cluster (The Tooth Counter)
 print(f"debug - Max x:{points[:,0].max()},Min x:{points[:,0].min()}")
 clustering = DBSCAN(eps=0.00016659, min_samples=40).fit(points) 
 planar_entities=slice_2d.to_planar()
 print(len(slice_2d.entities))

 
    #calculate the number of unique clusters(Teeth)
 tooth_count=len(set(clustering.labels_))-(1 if -1 in clustering.labels_ else 0)
 print(f"\n---KNOWLEDGE VECTOR(KV)---")
 print(f"STRUCTURAL INVARIANTS DETECTED :{tooth_count}Teeth")
    #final cryptographic hash
 kv_string=f"RAD_0{{PNT:{tooth_count}}}"
 final_hash=hashlib.sha256(kv_string.encode()).hexdigest()
 print(f"FINAL ROTATION-INVARIANT HASH:{final_hash}")
 print("-----------------------------------\n")
    #visual validation
 slice_2d.show()
else:
  print("error:could not generate 2d slice.")

    
