#!/usr/bin/env python3
"""Fortinet captive-portal auto-login.

Checks internet connectivity periodically and, when the connection is
blocked by a Fortinet (FortiGate) captive portal, logs in automatically.
Works on Windows, macOS and Linux.
"""
import argparse
import configparser
import logging
import os
import re
import sys
import time
from logging.handlers import RotatingFileHandler
from pathlib import Path
from urllib.parse import urljoin

import requests
from bs4 import BeautifulSoup

BASE_DIR = Path(__file__).resolve().parent
DEFAULT_CONFIG = BASE_DIR / "config.ini"

DEFAULTS = {
    "check_interval": "60",
    "check_url": "http://neverssl.com/",
    "verify_url": "http://connectivitycheck.gstatic.com/generate_204",
    "log_file": str(BASE_DIR / "fortinet_autologin.log"),
    "user_agent": "Mozilla/5.0",
}

log = logging.getLogger("fortinet_autologin")


def load_config(path: Path) -> dict:
    """Load settings from config.ini; env vars override the file."""
    parser = configparser.ConfigParser()
    parser.read_dict({"fortinet": DEFAULTS})
    if path.exists():
        parser.read(path)
    cfg = dict(parser["fortinet"])

    cfg["username"] = os.environ.get("FORTINET_USERNAME", cfg.get("username", ""))
    cfg["password"] = os.environ.get("FORTINET_PASSWORD", cfg.get("password", ""))
    cfg["check_interval"] = int(cfg["check_interval"])

    if not cfg["username"] or not cfg["password"]:
        sys.exit(
            "Missing credentials. Set them in config.ini or via the "
            "FORTINET_USERNAME / FORTINET_PASSWORD environment variables."
        )
    return cfg


def setup_logging(log_file: str) -> None:
    fmt = logging.Formatter("%(asctime)s %(levelname)s %(message)s")
    log.setLevel(logging.INFO)
    file_handler = RotatingFileHandler(log_file, maxBytes=1_000_000, backupCount=3)
    file_handler.setFormatter(fmt)
    console = logging.StreamHandler()
    console.setFormatter(fmt)
    log.addHandler(file_handler)
    log.addHandler(console)


class FortinetLogin:
    def __init__(self, cfg: dict):
        self.cfg = cfg
        self.session = requests.Session()
        self.headers = {"User-Agent": cfg["user_agent"]}

    def internet_available(self) -> bool:
        try:
            r = self.session.get(
                self.cfg["verify_url"], timeout=5, allow_redirects=False
            )
            return r.status_code == 204
        except requests.RequestException:
            return False

    def login(self) -> bool:
        # Step 1: hit a plain-HTTP page so the portal can intercept it
        r = self.session.get(self.cfg["check_url"], headers=self.headers, timeout=10)

        # Step 2: find the portal redirect
        m = re.search(r"""window\.location\s*=\s*["']([^"']+)["']""", r.text)
        if not m:
            log.info("No portal redirect found; assuming already logged in.")
            return self.internet_available()
        login_url = m.group(1)
        log.info("Portal login URL: %s", login_url)

        # Step 3: fetch the login form and read hidden fields
        page = self.session.get(login_url, headers=self.headers, timeout=10)
        soup = BeautifulSoup(page.text, "html.parser")
        magic = soup.find("input", {"name": "magic"})
        redir = soup.find("input", {"name": "4Tredir"})
        if magic is None:
            log.error("Login form not found (no 'magic' field).")
            return False

        payload = {
            "username": self.cfg["username"],
            "password": self.cfg["password"],
            "magic": magic["value"],
            "4Tredir": redir["value"] if redir is not None else "",
        }

        # Step 4: submit to the form's action (falls back to the portal root)
        form = magic.find_parent("form")
        action = (form.get("action") if form else None) or "/"
        post_url = urljoin(login_url, action)
        resp = self.session.post(
            post_url,
            headers=self.headers,
            data=payload,
            allow_redirects=True,
            timeout=10,
        )
        log.info("POST %s -> %s", post_url, resp.status_code)

        time.sleep(2)
        return self.internet_available()


def main() -> None:
    ap = argparse.ArgumentParser(description="Fortinet captive-portal auto-login")
    ap.add_argument("-c", "--config", type=Path, default=DEFAULT_CONFIG)
    ap.add_argument("--once", action="store_true", help="check/login once and exit")
    args = ap.parse_args()

    cfg = load_config(args.config)
    setup_logging(cfg["log_file"])
    client = FortinetLogin(cfg)

    while True:
        try:
            if client.internet_available():
                log.info("Internet OK")
            else:
                log.warning("Internet unavailable. Attempting login...")
                if client.login():
                    log.info("Login successful")
                else:
                    log.error("Login failed")
        except Exception:
            log.exception("Login attempt failed; will retry later.")

        if args.once:
            break
        time.sleep(cfg["check_interval"])


if __name__ == "__main__":
    try:
        main()
    except KeyboardInterrupt:
        pass
