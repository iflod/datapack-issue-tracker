import os
import json
import datetime
import requests

# === CONFIGURAZIONE ===
GITHUB_OWNER = "iflod"
GITHUB_REPO = "datapack-archive"
GITHUB_PATH = ""

REMOTE_SERVER = "http://45.91.106.12/check"
LOG_DIR = "logs"

# === CREAZIONE CARTELLA LOG ===
if not os.path.exists(LOG_DIR):
    os.makedirs(LOG_DIR)

# === CREAZIONE FILE LOG DEL GIORNO ===
today = datetime.date.today().strftime("%Y-%m-%d")
log_file_path = os.path.join(LOG_DIR, f"{today}.log")

def write_log(msg: str):
    with open(log_file_path, "a", encoding="utf-8") as f:
        f.write(msg + "\n")

# === FUNZIONE PER RECUPERARE I FILE GITHUB ===
def get_github_directory(owner, repo, path):
    url = f"https://api.github.com/repos/{owner}/{repo}/contents/{path}"
    try:
        response = requests.get(url, timeout=5)

        if response.status_code != 200:
            write_log(f"[ERROR] GitHub API returned {response.status_code}: {response.text}")
            return []

        return response.json()

    except Exception as e:
        write_log(f"[ERROR] Cannot fetch GitHub path '{path}': {e}")
        return []

# === FUNZIONE PER CONTROLLARE IL SERVER REMOTO ===
def check_remote_server(filename):
    try:
        response = requests.get(f"{REMOTE_SERVER}?file={filename}", timeout=2)

        if response.status_code == 200:
            return True, None

        return False, response.reason or "Unknown error"

    except Exception as e:
        return False, str(e)

# === PROCESSO PRINCIPALE ===
def main():
    write_log(f"[INFO] Starting scan at {datetime.datetime.now()}")

    files = get_github_directory(GITHUB_OWNER, GITHUB_REPO, GITHUB_PATH)

    for item in files:
        if item.get("type") == "file":
            filename = item["name"]
            status, reason = check_remote_server(filename)

            if status:
                write_log(f"[OK] {filename}")
            else:
                write_log(f"[FAIL] {filename}: {reason}")

    write_log("[INFO] Scan completed.")

if __name__ == "__main__":
    main()
