from db_connection import get_connection


def fetch_pending_bills():
    """
    Fetch pending receivable bills from SQL Server.
    Only rows with SyncStatus = 'Pending' will be selected.
    """

    conn = get_connection()

    if conn is None:

        print("Cannot fetch data because SQL Server connection failed.")

        return []

    try:

        cursor = conn.cursor()

        query = """
        SELECT
            ID,
            BillDate,
            RefNo,
            PartyName,
            PendingAmount,
            DueDate,
            VoucherType,
            Narration,
            SyncStatus,
            CreatedAt
        FROM dbo.ReceivableBillsSync
        WHERE SyncStatus = 'Pending'
        ORDER BY ID ASC;
        """

        cursor.execute(query)

        rows = cursor.fetchall()

        return rows

    except Exception as e:

        print("Error while fetching pending receivable bills")

        print("Error:", e)

        return []

    finally:

        conn.close()


if __name__ == "__main__":

    bills = fetch_pending_bills()

    print("\nPending Receivable Bills:")

    if not bills:

        print("No pending bills found.")

    else:

        for bill in bills:

            print("--------------------------------")

            print("ID:", bill.ID)

            print("Bill Date:", bill.BillDate)

            print("Ref No:", bill.RefNo)

            print("Party Name:", bill.PartyName)

            print("Pending Amount:", bill.PendingAmount)

            print("Due Date:", bill.DueDate)

            print("Voucher Type:", bill.VoucherType)

            print("Narration:", bill.Narration)

            print("Sync Status:", bill.SyncStatus)

            print("Created At:", bill.CreatedAt)