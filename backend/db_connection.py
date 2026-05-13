import pyodbc
from config import CONN_STR


def get_connection():

    """
    Create SQL Server connection
    and return connection object.
    """

    try:

        conn = pyodbc.connect(CONN_STR)

        print("\n" + "=" * 50)
        print("SQL Server Connected Successfully")
        print("=" * 50)

        return conn

    except Exception as e:

        print("\n" + "=" * 50)
        print("SQL Server Connection Failed")
        print("Error :", e)
        print("=" * 50)

        return None


def test_database():

    """
    Test SQL Server database connection.
    """

    conn = get_connection()

    if conn is None:

        print("Database connection test failed.")

        return

    try:

        cursor = conn.cursor()

        # Current Database Name
        cursor.execute("SELECT DB_NAME()")

        database_name = cursor.fetchone()[0]

        print("Connected Database :", database_name)

        # Current SQL Server Time
        cursor.execute("SELECT GETDATE()")

        server_time = cursor.fetchone()[0]

        print("SQL Server Time    :", server_time)

        # Table Check
        cursor.execute("""
            SELECT COUNT(*)
            FROM dbo.ReceivableBillsSync
        """)

        total_rows = cursor.fetchone()[0]

        print("Total Table Rows   :", total_rows)

        print("\nDatabase connection test successful.")

    except Exception as e:

        print("\nDatabase test failed.")

        print("Error :", e)

    finally:

        conn.close()

        print("\nSQL Server Connection Closed")


if __name__ == "__main__":

    test_database()