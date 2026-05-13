import tkinter as tk
from tkinter import messagebox
from tkcalendar import DateEntry

from db_connection import get_connection


TABLE_NAME = "ReceivableBillsSync"


def clear_fields():

    ref_no_entry.delete(0, tk.END)

    party_name_entry.delete(0, tk.END)

    amount_entry.delete(0, tk.END)

    narration_entry.delete("1.0", tk.END)


def save_bill():

    bill_date = bill_date_entry.get_date()

    ref_no = ref_no_entry.get().strip()

    party_name = party_name_entry.get().strip()

    pending_amount = amount_entry.get().strip()

    due_date = due_date_entry.get_date()

    narration = narration_entry.get("1.0", tk.END).strip()

    if not ref_no:

        messagebox.showerror(
            "Validation Error",
            "Ref No is required"
        )

        return

    if not party_name:

        messagebox.showerror(
            "Validation Error",
            "Party Name is required"
        )

        return

    if not pending_amount:

        messagebox.showerror(
            "Validation Error",
            "Pending Amount is required"
        )

        return

    try:

        pending_amount = float(pending_amount)

    except ValueError:

        messagebox.showerror(
            "Validation Error",
            "Pending Amount must be numeric"
        )

        return

    conn = get_connection()

    if conn is None:

        messagebox.showerror(
            "Database Error",
            "SQL Server connection failed"
        )

        return

    try:

        cursor = conn.cursor()

        insert_query = f"""
        INSERT INTO dbo.{TABLE_NAME}
        (
            BillDate,
            RefNo,
            PartyName,
            PendingAmount,
            DueDate,
            VoucherType,
            Narration,
            SyncStatus
        )
        VALUES
        (
            ?, ?, ?, ?, ?, ?, ?, ?
        )
        """

        cursor.execute(
            insert_query,
            (
                bill_date,
                ref_no,
                party_name,
                pending_amount,
                due_date,
                "Sales",
                narration,
                "Pending"
            )
        )

        conn.commit()

        messagebox.showinfo(
            "Success",
            "Bill saved successfully in SQL Server"
        )

        clear_fields()

    except Exception as e:

        messagebox.showerror(
            "Database Error",
            str(e)
        )

    finally:

        conn.close()


# ==================================================
# MAIN WINDOW
# ==================================================

root = tk.Tk()

root.title("Receivable Bills Entry Application")

root.geometry("520x560")

root.resizable(False, False)


# ==================================================
# TITLE
# ==================================================

title_label = tk.Label(
    root,
    text="Receivable Bills Entry",
    font=("Arial", 18, "bold")
)

title_label.pack(pady=15)


# ==================================================
# FORM FRAME
# ==================================================

form_frame = tk.Frame(root)

form_frame.pack(pady=10)


# ==================================================
# BILL DATE
# ==================================================

tk.Label(
    form_frame,
    text="Bill Date",
    font=("Arial", 11)
).grid(row=0, column=0, sticky="w", pady=8)

bill_date_entry = DateEntry(
    form_frame,
    width=30,
    date_pattern="yyyy-mm-dd"
)

bill_date_entry.grid(row=0, column=1, pady=8)


# ==================================================
# REF NO
# ==================================================

tk.Label(
    form_frame,
    text="Ref No",
    font=("Arial", 11)
).grid(row=1, column=0, sticky="w", pady=8)

ref_no_entry = tk.Entry(
    form_frame,
    width=33
)

ref_no_entry.grid(row=1, column=1, pady=8)


# ==================================================
# PARTY NAME
# ==================================================

tk.Label(
    form_frame,
    text="Party Name",
    font=("Arial", 11)
).grid(row=2, column=0, sticky="w", pady=8)

party_name_entry = tk.Entry(
    form_frame,
    width=33
)

party_name_entry.grid(row=2, column=1, pady=8)


# ==================================================
# PENDING AMOUNT
# ==================================================

tk.Label(
    form_frame,
    text="Pending Amount",
    font=("Arial", 11)
).grid(row=3, column=0, sticky="w", pady=8)

amount_entry = tk.Entry(
    form_frame,
    width=33
)

amount_entry.grid(row=3, column=1, pady=8)


# ==================================================
# DUE DATE
# ==================================================

tk.Label(
    form_frame,
    text="Due Date",
    font=("Arial", 11)
).grid(row=4, column=0, sticky="w", pady=8)

due_date_entry = DateEntry(
    form_frame,
    width=30,
    date_pattern="yyyy-mm-dd"
)

due_date_entry.grid(row=4, column=1, pady=8)


# ==================================================
# NARRATION
# ==================================================

tk.Label(
    form_frame,
    text="Narration",
    font=("Arial", 11)
).grid(row=5, column=0, sticky="nw", pady=8)

narration_entry = tk.Text(
    form_frame,
    width=25,
    height=5
)

narration_entry.grid(row=5, column=1, pady=8)


# ==================================================
# SAVE BUTTON
# ==================================================

save_button = tk.Button(
    root,
    text="Save Bill",
    font=("Arial", 12, "bold"),
    width=20,
    height=2,
    command=save_bill
)

save_button.pack(pady=25)


# ==================================================
# START APPLICATION
# ==================================================

root.mainloop()