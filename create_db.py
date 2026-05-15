import sqlite3
import hashlib

# 1. Generate the exact "Golden Hash" for the 20-tooth gear
kv_string = "RAD_0{PNT:20}"
golden_hash = hashlib.sha256(kv_string.encode()).hexdigest()

# 2. Connect to the local database (this creates gear_vault.db)
conn = sqlite3.connect('gear_vault.db')
cursor = conn.cursor()

# 3. Build the secure ledger (Table)
cursor.execute('''
    CREATE TABLE IF NOT EXISTS authorized_gears (
        id INTEGER PRIMARY KEY,
        part_name TEXT NOT NULL,
        expected_hash TEXT NOT NULL
    )
''')

# 4. Clear out any old test data to keep the vault clean
cursor.execute("DELETE FROM authorized_gears")

# 5. Insert the authorized gear and its matching hash into the vault
cursor.execute("INSERT INTO authorized_gears (part_name, expected_hash) VALUES (?, ?)", 
               ("20_Tooth_Gear_V1", golden_hash))

# 6. Save changes and lock the vault
conn.commit()
conn.close()

print("✅ Digital Vault created successfully!")
print(f"🔒 Locked Golden Hash for 20_Tooth_Gear_V1: {golden_hash}")