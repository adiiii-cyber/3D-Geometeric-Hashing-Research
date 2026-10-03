import sqlite3
import os
import glob
from gear_auth import generate_3d_hash
from datetime import datetime

def init_and_populate_db():
    conn = sqlite3.connect('gear_vault.db')
    cursor = conn.cursor()

    # Create the correct table that the Streamlit app is looking for
    cursor.execute('''
        CREATE TABLE IF NOT EXISTS cad_vault (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            filename TEXT UNIQUE,
            reference_hash TEXT,
            date_added TEXT
        )
    ''')
    
    # Clear old data to prevent conflicts
    cursor.execute('DELETE FROM cad_vault')

    print("Scanning ./testmodels/ for baseline CAD files...")
    files = glob.glob('./testmodels/*.STEP') + glob.glob('./testmodels/*.stl')

    for file_path in files:
        filename = os.path.basename(file_path)
        
        if 'invariant' in filename.lower() or 'tampered' in filename.lower():
            continue

        print(f"Processing baseline model: {filename}...")
        file_hash = generate_3d_hash(file_path)

        if file_hash:
            cursor.execute('''
                INSERT OR REPLACE INTO cad_vault (filename, reference_hash, date_added)
                VALUES (?, ?, ?)
            ''', (filename, file_hash, datetime.now().strftime("%Y-%m-%d %H:%M:%S")))
            print(f"  -> Registered in Vault: {file_hash[:15]}...")

    conn.commit()
    conn.close()
    print("\nDatabase populated successfully! The Vault is secured.")

if __name__ == "__main__":
    init_and_populate_db()