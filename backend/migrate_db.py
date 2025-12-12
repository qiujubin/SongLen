from app.database import engine
from sqlalchemy import text

def migrate():
    with engine.connect() as conn:
        try:
            # Check if columns exist
            result = conn.execute(text("SELECT column_name FROM information_schema.columns WHERE table_name='scores' AND column_name='sheet_type'"))
            if not result.scalar():
                print("Adding sheet_type column...")
                conn.execute(text("ALTER TABLE scores ADD COLUMN sheet_type VARCHAR DEFAULT 'file'"))
            
            result = conn.execute(text("SELECT column_name FROM information_schema.columns WHERE table_name='scores' AND column_name='sheet_text'"))
            if not result.scalar():
                print("Adding sheet_text column...")
                conn.execute(text("ALTER TABLE scores ADD COLUMN sheet_text TEXT"))
                
            conn.commit()
            print("Migration successful.")
        except Exception as e:
            print(f"Migration failed: {e}")
            conn.rollback()

if __name__ == "__main__":
    migrate()
