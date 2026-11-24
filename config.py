import os
from csi3335f2026 import mysql

# Specifications for reading settings for the app:
class Config:
  # Dynamically construct the URI using the keys from the csi3335f2025.py dictionary
  SECRET_KEY = os.environ.get("SECRET_KEY") or "dev-fallback-secret-key-for-baseball-app" # allows for error handling and session management
  SQLALCHEMY_DATABASE_URI = (
      f"mysql+pymysql://{mysql['user']}:{mysql['password']}"
      f"@{mysql.get('host', mysql.get('location'))}/{mysql['database']}"
  )
  # current setup is sensitive to @, /, : - ensure proper escaping if necessary