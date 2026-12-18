import pyodbc

def get_connection():

    connection_string = (
        "DRIVER={ODBC Driver 17 for SQL Server};"
        "SERVER=.;"
        "DATABASE=instnwnd_131;"
        "Trusted_Connection=yes;"
    )

    connection = pyodbc.connect(connection_string)

    return connection