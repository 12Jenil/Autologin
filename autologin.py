import re
import time
import requests
from bs4 import BeautifulSoup
import logging

logging.basicConfig(
    filename="fortinet_autologin.log",
    level=logging.INFO,
    format="%(asctime)s %(levelname)s %(message)s"
)

CHECK_INTERVAL = 60  # seconds

USERNAME = "user" # please provide your cridentials
PASSWORD = "pwd"  # please provide your cridentials

CHECK_URL = "http://neverssl.com/"
VERIFY_URL = "http://connectivitycheck.gstatic.com/generate_204"

HEADERS = {
    "User-Agent": "Mozilla/5.0"
}

session = requests.Session()


def internet_available():
    try:
        r = session.get(VERIFY_URL, timeout=5)
        return r.status_code == 204
    except:
        return False


def login():

    # Step 1
    r = session.get(
        CHECK_URL,
        headers=HEADERS,
        timeout=10
    )

    # Already authenticated
    if "window.location" not in r.text:
        print("Already logged in.")
        return True

    # Step 2
    m = re.search(r'window.location="([^"]+)"', r.text)

    if not m:
        print("Cannot locate Fortinet login page.")
        return False

    login_url = m.group(1)

    print("Login URL:", login_url)

    # Step 3
    page = session.get(
        login_url,
        headers=HEADERS,
        timeout=10
    )

    soup = BeautifulSoup(page.text, "html.parser")

    magic = soup.find("input", {"name": "magic"})["value"]
    redir = soup.find("input", {"name": "4Tredir"})["value"]

    payload = {
        "username": USERNAME,
        "password": PASSWORD,
        "magic": magic,
        "4Tredir": redir
    }

    # Step 4
    response = session.post(
        "http://192.168.40.2:1000/",
        headers=HEADERS,
        data=payload,
        allow_redirects=True,
        timeout=10
    )

    print("POST:", response.status_code)

    time.sleep(2)

    return internet_available()


if __name__ == "__main__":

    while True:
        try:
            if internet_available():
                print("Internet OK")
            else:
                logging.warning("Internet unavailable. Attempting login...")
                if login():
                    logging.info("Login successful")
                else:
                    logging.error("Login failed")

        except Exception as e:
            logging.error("Login failed due to connection issues. Will try after some time.")

        time.sleep(CHECK_INTERVAL)
