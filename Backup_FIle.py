import os
import subprocess
from datetime import datetime

DB_USER = "admin_1"
DB_PASS = "admin"
DB_NAME = "project_test"
BACKUP_DIR = r"D:\CADT\Year 2\Coding In Python\CADT\backup"
MYSQLDUMP_PATH = r"C:\Program Files\MySQL\MySQL Server 8.0\bin\mysqldump.exe"
KEEP_LATEST = 5

os.makedirs(BACKUP_DIR, exist_ok=True)

timestamp = datetime.now().strftime("%Y-%m-%d_%Hh%Mmn%Ss")
backup_file = os.path.join(BACKUP_DIR, f"{DB_NAME}_{timestamp}.sql")

cmd = [
    MYSQLDUMP_PATH,
    f"-u{DB_USER}",
    f"-p{DB_PASS}",
    DB_NAME
]

# Run mysqldump and capture output
result = subprocess.run(cmd, capture_output=True, text=True)

# ✅ Use returncode to decide success/failure
if result.returncode != 0:
    print("Backup failed:")
    print(result.stderr)
else:
    # Write dump to file only on success
    with open(backup_file, "w", encoding="utf-8") as f:
        f.write(result.stdout)

    print(f"Backup completed successfully: {backup_file}")

    # Cleanup: keep only latest 5
    backups = [
        os.path.join(BACKUP_DIR, name)
        for name in os.listdir(BACKUP_DIR)
        if name.startswith(f"{DB_NAME}_") and name.endswith(".sql")
    ]
    backups.sort(key=os.path.getmtime)

    while len(backups) > KEEP_LATEST:
        oldest = backups.pop(0)
        try:
            os.remove(oldest)
            print(f"Deleted old backup: {oldest}")
        except Exception as e:
            print(f"Could not delete {oldest}: {e}")

    # Optional: show warnings (but still succeeded)
    if result.stderr.strip():
        print("mysqldump warnings:")
        print(result.stderr)
