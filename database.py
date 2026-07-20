import MySQLdb

def get_connection():

    connection = MySQLdb.connect(
        host="localhost",
        user="root",
        password="Please@2025#",
        database="payroll_db"
    )

    return connection