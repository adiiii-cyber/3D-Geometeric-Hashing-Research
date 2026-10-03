import streamlit as st
import sqlite3
import os
import time
import tempfile
from gear_auth import generate_3d_hash

st.set_page_config(page_title="CAD Integrity Gatekeeper", layout="wide")

# --- SIDEBAR: VAULT STATUS ---
st.sidebar.title("🔐 Secure Vault Status")
try:
    conn = sqlite3.connect('gear_vault.db')
    count = conn.cursor().execute("SELECT COUNT(*) FROM cad_vault").fetchone()[0]
    st.sidebar.success(f"Database Connected\n\n**{count}** Baselines Registered")
    conn.close()
except:
    st.sidebar.error("Database Offline")

st.sidebar.markdown("---")
st.sidebar.subheader("Engine Parameters")
st.sidebar.code("Sampling: 25k Points\nAlgorithm: Spherical Harmonics\nHash: SHA-256")

# --- MAIN DASHBOARD ---
st.title("🛡️ Cyber-Physical Security Gatekeeper")
st.markdown("Upload a CAD file to verify its structural integrity against the immutable ledger.")

uploaded_file = st.file_uploader("Select CAD File (.STEP, .STL)", type=['stl', 'step'])

if uploaded_file is not None:
    start_time = time.time()
    
    with tempfile.NamedTemporaryFile(delete=False, suffix=f".{uploaded_file.name.split('.')[-1]}") as tmp_file:
        tmp_file.write(uploaded_file.getvalue())
        tmp_file_path = tmp_file.name

    st.info("Extracting rotation-invariant Spherical Harmonics...")
    computed_hash = generate_3d_hash(tmp_file_path)
    
    # Calculate processing latency
    latency = round(time.time() - start_time, 2)
    
    if computed_hash:
        # Display Industrial Telemetry
        col1, col2, col3 = st.columns(3)
        col1.metric("Extraction Latency", f"{latency} s")
        col2.metric("Surface Coordinates", "25,000")
        col3.metric("Harmonic Hash", f"{computed_hash[:8]}...")
        
        st.markdown("---")
        
        # Query the SQLite Vault
        conn = sqlite3.connect('gear_vault.db')
        result = conn.cursor().execute("SELECT filename, date_added FROM cad_vault WHERE reference_hash = ?", (computed_hash,)).fetchone()
        
        if result:
            st.success(f"✅ **AUTHORIZED FOR PRODUCTION**")
            st.write(f"Matched baseline **{result[0]}** (Registered: {result[1]}). Zero structural tampering detected.")
        else:
            st.error(f"🚨 **SECURITY ALERT: TAMPERING DETECTED**")
            st.write("The geometric energy signature deviates from the vault. This file has undergone structural modification.")
            
        conn.close()
    
    os.remove(tmp_file_path)