SERVER = r"DESKTOP-EKDKIFK\SQLEXPRESS"

DATABASE = "TallyWindowAppDB"

CONN_STR = (
    r"DRIVER={ODBC Driver 17 for SQL Server};"
    rf"SERVER={SERVER};"
    rf"DATABASE={DATABASE};"
    r"Trusted_Connection=yes;"
)

TALLY_URL = "http://127.0.0.1:9000"