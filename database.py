import mysql.connector

def get_db_connection():
    connection = mysql.connector.connect(
        host="localhost",
        user="root",
        password="abc123456",
        database="foodrescue"
    )
    return connection