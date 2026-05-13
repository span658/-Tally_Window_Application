import html
import requests
from datetime import datetime

from config import TALLY_URL
from fetch_parties import fetch_pending_bills
from db_connection import get_connection


COMPANY_NAME = "Saha Steel Pvt. Ltd."
SALES_LEDGER = "Sales"


def safe_xml(value):
    if value is None:
        return ""
    return html.escape(str(value).strip(), quote=True)


def tally_date(value):
    if value is None:
        return datetime.today().strftime("%Y%m%d")

    if isinstance(value, datetime):
        return value.strftime("%Y%m%d")

    value = str(value).strip()

    for fmt in ["%Y-%m-%d", "%d-%m-%Y", "%d-%b-%y", "%d-%b-%Y"]:
        try:
            return datetime.strptime(value, fmt).strftime("%Y%m%d")
        except:
            pass

    return datetime.today().strftime("%Y%m%d")


def generate_party_ledger_xml(party_name):
    party_name = safe_xml(party_name)

    return f"""
<ENVELOPE>
 <HEADER>
  <TALLYREQUEST>Import Data</TALLYREQUEST>
 </HEADER>

 <BODY>
  <IMPORTDATA>
   <REQUESTDESC>
    <REPORTNAME>All Masters</REPORTNAME>
    <STATICVARIABLES>
     <SVCURRENTCOMPANY>{safe_xml(COMPANY_NAME)}</SVCURRENTCOMPANY>
    </STATICVARIABLES>
   </REQUESTDESC>

   <REQUESTDATA>
    <TALLYMESSAGE xmlns:UDF="TallyUDF">
     <LEDGER NAME="{party_name}" ACTION="Create">
      <NAME>{party_name}</NAME>
      <PARENT>Sundry Debtors</PARENT>
      <ISBILLWISEON>Yes</ISBILLWISEON>
      <ISCOSTCENTRESON>No</ISCOSTCENTRESON>
      <AFFECTSSTOCK>No</AFFECTSSTOCK>
      <OPENINGBALANCE>0</OPENINGBALANCE>
     </LEDGER>
    </TALLYMESSAGE>
   </REQUESTDATA>
  </IMPORTDATA>
 </BODY>
</ENVELOPE>
"""


def generate_sales_ledger_xml():
    sales_ledger = safe_xml(SALES_LEDGER)

    return f"""
<ENVELOPE>
 <HEADER>
  <TALLYREQUEST>Import Data</TALLYREQUEST>
 </HEADER>

 <BODY>
  <IMPORTDATA>
   <REQUESTDESC>
    <REPORTNAME>All Masters</REPORTNAME>
    <STATICVARIABLES>
     <SVCURRENTCOMPANY>{safe_xml(COMPANY_NAME)}</SVCURRENTCOMPANY>
    </STATICVARIABLES>
   </REQUESTDESC>

   <REQUESTDATA>
    <TALLYMESSAGE xmlns:UDF="TallyUDF">
     <LEDGER NAME="{sales_ledger}" ACTION="Create">
      <NAME>{sales_ledger}</NAME>
      <PARENT>Sales Accounts</PARENT>
      <ISBILLWISEON>No</ISBILLWISEON>
      <AFFECTSSTOCK>No</AFFECTSSTOCK>
      <OPENINGBALANCE>0</OPENINGBALANCE>
     </LEDGER>
    </TALLYMESSAGE>
   </REQUESTDATA>
  </IMPORTDATA>
 </BODY>
</ENVELOPE>
"""


def generate_sales_voucher_xml(bill):
    bill_date = tally_date(bill.BillDate)
    due_date = tally_date(bill.DueDate)

    ref_no = safe_xml(bill.RefNo)
    party_name = safe_xml(bill.PartyName)

    narration = safe_xml(
        bill.Narration or "Dummy receivable bill created from SQL Server"
    )

    amount = abs(float(bill.PendingAmount))

    return f"""
<ENVELOPE>
 <HEADER>
  <TALLYREQUEST>Import Data</TALLYREQUEST>
 </HEADER>

 <BODY>
  <IMPORTDATA>
   <REQUESTDESC>
    <REPORTNAME>Vouchers</REPORTNAME>
    <STATICVARIABLES>
     <SVCURRENTCOMPANY>{safe_xml(COMPANY_NAME)}</SVCURRENTCOMPANY>
    </STATICVARIABLES>
   </REQUESTDESC>

   <REQUESTDATA>
    <TALLYMESSAGE xmlns:UDF="TallyUDF">

     <VOUCHER VCHTYPE="Sales" ACTION="Create" OBJVIEW="Accounting Voucher View">

      <DATE>{bill_date}</DATE>
      <EFFECTIVEDATE>{bill_date}</EFFECTIVEDATE>
      <VOUCHERTYPENAME>Sales</VOUCHERTYPENAME>
      <VOUCHERNUMBER>{ref_no}</VOUCHERNUMBER>
      <REFERENCE>{ref_no}</REFERENCE>
      <PARTYLEDGERNAME>{party_name}</PARTYLEDGERNAME>
      <PERSISTEDVIEW>Accounting Voucher View</PERSISTEDVIEW>
      <ISINVOICE>No</ISINVOICE>
      <NARRATION>{narration}</NARRATION>

      <ALLLEDGERENTRIES.LIST>
       <LEDGERNAME>{party_name}</LEDGERNAME>
       <ISDEEMEDPOSITIVE>Yes</ISDEEMEDPOSITIVE>
       <ISPARTYLEDGER>Yes</ISPARTYLEDGER>
       <AMOUNT>-{amount}</AMOUNT>

       <BILLALLOCATIONS.LIST>
        <NAME>{ref_no}</NAME>
        <BILLTYPE>New Ref</BILLTYPE>
        <BILLCREDITPERIOD JD="{due_date}"></BILLCREDITPERIOD>
        <AMOUNT>-{amount}</AMOUNT>
       </BILLALLOCATIONS.LIST>
      </ALLLEDGERENTRIES.LIST>

      <ALLLEDGERENTRIES.LIST>
       <LEDGERNAME>{safe_xml(SALES_LEDGER)}</LEDGERNAME>
       <ISDEEMEDPOSITIVE>No</ISDEEMEDPOSITIVE>
       <AMOUNT>{amount}</AMOUNT>
      </ALLLEDGERENTRIES.LIST>

     </VOUCHER>

    </TALLYMESSAGE>
   </REQUESTDATA>
  </IMPORTDATA>
 </BODY>
</ENVELOPE>
"""


def send_to_tally(xml, title):
    response = requests.post(
        TALLY_URL,
        data=xml.encode("utf-8"),
        headers={"Content-Type": "text/xml"}
    )

    print("\n" + "=" * 50)
    print(title)
    print("=" * 50)
    print(response.text)
    print("=" * 50 + "\n")

    return response.text


def update_status(row_id, status):
    conn = get_connection()
    cursor = conn.cursor()

    cursor.execute(
        """
        UPDATE dbo.ReceivableBillsSync
        SET SyncStatus = ?,
            SyncedAt = GETDATE()
        WHERE ID = ?
        """,
        status,
        row_id
    )

    conn.commit()
    conn.close()


def is_success(response):
    return (
        "<CREATED>1</CREATED>" in response
        or "<ALTERED>1</ALTERED>" in response
        or "<IGNORED>1</IGNORED>" in response
        or "<ERRORS>0</ERRORS>" in response
    )


if __name__ == "__main__":

    print("Starting SQL to Tally Receivable Sync")

    bills = fetch_pending_bills()

    print("Pending Bills Found:", len(bills))

    sales_ledger_xml = generate_sales_ledger_xml()

    send_to_tally(
        sales_ledger_xml,
        "SALES LEDGER CREATE RESPONSE"
    )

    for bill in bills:

        print("Processing Bill:")
        print("Ref No :", bill.RefNo)
        print("Party  :", bill.PartyName)

        party_ledger_xml = generate_party_ledger_xml(
            bill.PartyName
        )

        send_to_tally(
            party_ledger_xml,
            "PARTY LEDGER CREATE RESPONSE"
        )

        voucher_xml = generate_sales_voucher_xml(bill)

        voucher_response = send_to_tally(
            voucher_xml,
            "SALES VOUCHER CREATE RESPONSE"
        )

        if is_success(voucher_response):
            update_status(bill.ID, "Success")
            print("SUCCESS :", bill.RefNo)
        else:
            update_status(bill.ID, "Failed")
            print("FAILED :", bill.RefNo)

    print("\nSync Completed\n")