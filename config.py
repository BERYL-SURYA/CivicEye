import os
from dotenv import load_dotenv

load_dotenv(override=True)

class Config:

    SECRET_KEY = os.getenv("SECRET_KEY")

    MYSQL_HOST = os.getenv("MYSQL_HOST")
    MYSQL_USER = os.getenv("MYSQL_USER")
    MYSQL_PASSWORD = os.getenv("MYSQL_PASSWORD")
    MYSQL_DATABASE = os.getenv("MYSQL_DATABASE")

    MYSQL_PORT = int(os.getenv("MYSQL_PORT", 4000))
    MYSQL_SSL_CA = os.getenv(
        "MYSQL_SSL_CA",
        "/etc/ssl/certs/ca-certificates.crt"
    )

    UPLOAD_FOLDER = "uploads"

    MAX_CONTENT_LENGTH = 10 * 1024 * 1024