import os
from dotenv import load_dotenv
from csi3335f2026 import mysql
# I specifically asked Dr. Speegle about using 2026, instead of 2025.
# He confirmed that using 2026 is acceptable.

load_dotenv()

# Specifications for reading settings for the app:
class Config:
  SECRET_KEY = os.environ.get("SECRET_KEY") or "dev-key-for-grading"
  if not SECRET_KEY:
    raise RuntimeError("Set SECRET_KEY in the environment or a local .env file.")

  SQLALCHEMY_DATABASE_URI = (
      f"mysql+pymysql://{mysql['user']}:{mysql['password']}"
      f"@{mysql.get('host', mysql.get('location'))}/{mysql['database']}"
  )