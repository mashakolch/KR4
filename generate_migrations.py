# generate_migrations.py
import subprocess
import sqlite3

def run_migrations():
    subprocess.run(["alembic", "revision", "--autogenerate", "-m", "Create products table"])
    subprocess.run(["alembic", "upgrade", "head"])
    
    conn = sqlite3.connect("test.db")
    cursor = conn.cursor()
    cursor.execute("INSERT INTO products (title, price, count) VALUES (?, ?, ?)", 
                   ("Product 1", 99.99, 10))
    cursor.execute("INSERT INTO products (title, price, count) VALUES (?, ?, ?)", 
                   ("Product 2", 149.99, 5))
    conn.commit()
    conn.close()
    
    subprocess.run(["alembic", "revision", "--autogenerate", "-m", "Add description to products"])
    subprocess.run(["alembic", "upgrade", "head"])

if __name__ == "__main__":
    run_migrations()