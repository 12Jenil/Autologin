<<<<<<< HEAD
# Fortinet AutoLogin

A small Python script that keeps you logged in to a **Fortinet (FortiGate) captive portal**. It checks internet connectivity every 60 seconds, and when the connection is down it logs in to the portal automatically.

Works on **Windows, macOS and Linux**.

## How it works

1. Every `CHECK_INTERVAL` seconds (default 60), it requests `http://connectivitycheck.gstatic.com/generate_204`. A `204` response means the internet is working.
2. If the check fails, it requests `http://neverssl.com/`. The Fortinet firewall intercepts this and returns a page containing a `window.location="..."` redirect to the login page.
3. The script opens the login page and reads the hidden `magic` and `4Tredir` form fields.
4. It POSTs your username, password and those fields to the portal, waits 2 seconds, then verifies connectivity again.
5. Results are written to `fortinet_autologin.log`.

## Requirements

- Python 3.8+
- `requests` and `beautifulsoup4` (listed in `requirements.txt`)

## Configuration

Open `autologin.py` and edit these values:

```python
CHECK_INTERVAL = 60      # seconds between connectivity checks
USERNAME = "user"        # your portal username
PASSWORD = "pwd"         # your portal password
```

The login POST is sent to the portal address `http://192.168.40.2:1000/`, which is hard-coded in the script. If your network's portal uses a different address or port, change it in the `session.post(...)` call.

> **Security:** your password is stored in plain text in `autologin.py`. Never commit real credentials. Before pushing, keep placeholder values in the committed file, or run `git update-index --skip-worktree autologin.py` after editing locally.

## Quick start (manual run)

```bash
git clone https://github.com/<your-username>/fortinet-autologin.git
cd fortinet-autologin

python3 -m venv .venv
# macOS / Linux
source .venv/bin/activate
# Windows (PowerShell)
# .venv\Scripts\Activate.ps1

pip install -r requirements.txt
python autologin.py
```

Stop with `Ctrl+C`. Run it from the repo folder, since the log file is created in the current directory.

## Run automatically in the background

The scripts in `scripts/` create a virtual environment, install dependencies and register the script to start automatically. Edit your credentials in `autologin.py` **before** installing.

### Linux (systemd user service)

```bash
bash scripts/install-linux.sh
systemctl --user status fortinet-autologin
```

To start at boot, before you log in:

```bash
loginctl enable-linger $USER
```

Uninstall: `bash scripts/uninstall-linux.sh`

### macOS (launchd LaunchAgent)

```bash
bash scripts/install-macos.sh
launchctl print gui/$(id -u)/com.fortinet.autologin
```

Starts at login and restarts if it exits. Uninstall: `bash scripts/uninstall-macos.sh`

### Windows (Task Scheduler)

Open PowerShell in the repo folder:

```powershell
powershell -ExecutionPolicy Bypass -File scripts\install-windows.ps1
```

Creates a task named `FortinetAutoLogin` that runs hidden at logon. Uninstall:

```powershell
powershell -ExecutionPolicy Bypass -File scripts\uninstall-windows.ps1
```

## Logs

- `fortinet_autologin.log` in the repo folder holds warnings, successes and errors.
- On macOS, `stdout.log` and `stderr.log` also appear in the repo folder.
- Linux: `journalctl --user -u fortinet-autologin -f`

## Project structure

```
fortinet-autologin/
├── autologin.py          # the script
├── requirements.txt
├── scripts/
│   ├── install-linux.sh     / uninstall-linux.sh
│   ├── install-macos.sh     / uninstall-macos.sh
│   └── install-windows.ps1  / uninstall-windows.ps1
├── .gitignore
├── LICENSE
└── README.md
```

## Troubleshooting

| Problem | Fix |
|---|---|
| `Cannot locate Fortinet login page` | The portal didn't redirect. Confirm you are connected to the right network and that `http://neverssl.com/` shows the login page in a browser. |
| Login keeps failing | Check username/password, and confirm the portal POST address matches your network. |
| No log file appears | Run the script from the repo folder, or use the install scripts, which set the working directory. |
| Service won't start | Run `autologin.py` manually first to see the error. |

## Disclaimer

Use only on networks you are authorized to access, with your own credentials, and in line with your organization's policies.

## License

MIT, see [LICENSE](LICENSE).
=======
# Autologin
Wifi auto login code.
>>>>>>> 8e14da179c1275b2c7cd33c8cdb87764a5f9dfb8
