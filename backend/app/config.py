"""Application configuration."""

import os
from urllib.parse import quote_plus

def database_url(): 
    """Where the database is, in order of preference: 
        1) DATABASE_URL: a full URL (local runs and docker-compose)
        2) INSTANCE_CONNECTIONS_NAME + DB_PASS: cloud run with Cloud SQL. The password
            comes from Secret Manager, so it never appears in code or plani env vars. 
        3) A local SQlite file, so the API runs with no setup at all"""
    url = os.getenv("DATABASE_URL")
    if url: 
        return url

    instance = os.getenv("INSTANCE_CONNECTION_NAME")
    if instance: 
        user = os.getenv("DB_USER", "pantrypal")
        name = os.getenv("DB_NAME", "pantrypal")

        #quote_plus makes passwords with @ : / ? # etc. safe inside the URL
        password = quote_plus(os.getenv("DB_PASS", ""))
        return f"postgresql+psycopg2://{user}:{password}@/{name}?host=/cloudsql/{instance}"
    return "sqlite:///pantrypal.db"

class Config:
    # SECRET_KEY = os.getenv("DATABASE", "dev")
    SQLALCHEMY_DATABASE_URI = database_url()
    SQLALCHEMY_TRACK_MODIFICATIONS = False
    CORS_ORIGINS = os.getenv("CORS_ORIGINS", "*").split(",")
    USE_SOON_DAYS = int(os.getenv("USE_SOON_DAYS", "3"))

class TestConfig(Config): 
    TESTING = True
    SQLALCHEMY_DATABASE_URI = "sqlite:///:memory:"