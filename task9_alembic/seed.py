"""
Seed script — demonstrates the two-phase migration workflow:
  Phase 1: insert records into the table BEFORE description column exists (after migration 001)
  Phase 2: verify the table again AFTER migration 002 adds description
"""
from sqlalchemy import text
from app.database import engine


def seed_phase1():
    """Insert 2 products using only columns that exist after migration 001."""
    with engine.connect() as conn:
        conn.execute(
            text("INSERT INTO products (title, price, count) VALUES (:t, :p, :c)"),
            [
                {"t": "Laptop", "p": 999.99, "c": 10},
                {"t": "Mouse", "p": 29.99, "c": 50},
            ],
        )
        conn.commit()
        rows = conn.execute(text("SELECT id, title, price, count FROM products")).fetchall()
    print("After migration 001 — products table:")
    for row in rows:
        print(f"  {dict(row._mapping)}")


def verify_phase2():
    """Show all columns after migration 002 added description."""
    with engine.connect() as conn:
        rows = conn.execute(
            text("SELECT id, title, price, count, description FROM products")
        ).fetchall()
    print("After migration 002 — products table (with description):")
    for row in rows:
        print(f"  {dict(row._mapping)}")


if __name__ == "__main__":
    import sys
    phase = sys.argv[1] if len(sys.argv) > 1 else "1"
    if phase == "1":
        seed_phase1()
    else:
        verify_phase2()
