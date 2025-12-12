from app.database import engine
from sqlalchemy import text

def migrate():
    with engine.connect() as conn:
        try:
            # Check for sync_original
            result = conn.execute(text("SELECT column_name FROM information_schema.columns WHERE table_name='scores' AND column_name='sync_original'"))
            if not result.scalar():
                print("Adding sync_original column...")
                conn.execute(text("ALTER TABLE scores ADD COLUMN sync_original JSON"))
            
            # Check for sync_backing
            result = conn.execute(text("SELECT column_name FROM information_schema.columns WHERE table_name='scores' AND column_name='sync_backing'"))
            if not result.scalar():
                print("Adding sync_backing column...")
                conn.execute(text("ALTER TABLE scores ADD COLUMN sync_backing JSON"))
                
            # Check for sync_instrument
            result = conn.execute(text("SELECT column_name FROM information_schema.columns WHERE table_name='scores' AND column_name='sync_instrument'"))
            if not result.scalar():
                print("Adding sync_instrument column...")
                conn.execute(text("ALTER TABLE scores ADD COLUMN sync_instrument JSON"))

            conn.commit()
            print("Migration successful.")
        except Exception as e:
            print(f"Migration failed: {e}")
            conn.rollback()

if __name__ == "__main__":
    migrate()
