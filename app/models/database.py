import mysql.connector
from config import Config

def get_db_connection():

    try:

        connection = mysql.connector.connect(

            host=Config.MYSQL_HOST,
            port=Config.MYSQL_PORT,
            user=Config.MYSQL_USER,
            password=Config.MYSQL_PASSWORD,
            database=Config.MYSQL_DATABASE,

            ssl_ca=Config.MYSQL_SSL_CA,
            ssl_verify_cert=True,
            ssl_verify_identity=True,

            use_pure=True
        )

        return connection

    except mysql.connector.Error as error:

        print("Database Connection Error:", error)

        return None