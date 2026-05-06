import sqlite3

def update_db():
    conn = sqlite3.connect('mtto_maquinas.db')
    cursor = conn.cursor()
    try:
        cursor.execute("ALTER TABLE maintenance_records ADD COLUMN order_number VARCHAR(50)")
        print("Column order_number added.")
    except sqlite3.OperationalError as e:
        print("Error or already exists:", e)
    
    conn.commit()
    conn.close()

if __name__ == '__main__':
    update_db()
