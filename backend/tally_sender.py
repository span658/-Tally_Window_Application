import requests
from config import TALLY_URL


def send_to_tally(xml, title="TALLY REQUEST"):
    """
    Send XML request to Tally
    """

    try:

        response = requests.post(
            TALLY_URL,
            data=xml.encode("utf-8"),
            headers={"Content-Type": "text/xml"}
        )

        print("\n" + "=" * 60)
        print(title)
        print("=" * 60)

        print(response.text)

        print("=" * 60 + "\n")

        return response.text

    except Exception as e:

        print("Failed to send XML to Tally")

        print("Error:", e)

        return ""