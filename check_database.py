from app.models.database import get_db_connection


connection = get_db_connection()

if connection:

    print("CivicEye Database Connected Successfully!")

    connection.close()

else:

    print("Database Connection Failed!")