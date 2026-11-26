from datetime import datetime
import plistlib
import subprocess
import sys

from list_keys import get_available_keys
from sql_log import DB_PATH, ensure_schema, get_connection, insert_row


def get_value(data, path):
    curr = data
    for part in path.split("."):
        if isinstance(curr, dict) and part in curr:
            curr = curr[part]
        else:
            return None
    return curr.isoformat() if isinstance(curr, datetime) else curr


# defaults to thermal_pressure,smc.cpu_die if keys not provided
def main():
    req_keys = (
        sys.argv[1]
        if len(sys.argv) > 1 and sys.argv[1].strip()
        else "thermal_pressure,smc.cpu_die"
    )
    interval_sec = float(sys.argv[2]) if len(sys.argv) > 2 else 5.0

    requested = [k.strip() for k in req_keys.split(",") if k.strip()]
    samplers, available = get_available_keys()
    valid_keys = [k for k in requested if k in available]

    if not valid_keys:
        sys.exit("Error: None of the requested keys are available.")

    cmd = [
        "sudo",
        "powermetrics",
        "--samplers",
        ",".join(samplers),
        "--format",
        "plist",
        "-i",
        str(int(interval_sec * 1000)),
    ]
    proc = subprocess.Popen(cmd, stdout=subprocess.PIPE)
    schema_ready = False
    chunks = []

    print(f"Logging {valid_keys} every {interval_sec}s -> {DB_PATH}", flush=True)

    with get_connection() as conn:
        try:
            for ret_line in proc.stdout:
                line = ret_line.decode("utf-8", errors="ignore").strip("\x00")
                if not line.strip():
                    continue
                chunks.append(line)
                if "</plist>" in line:
                    sample = plistlib.loads("".join(chunks).encode("utf-8"))
                    chunks.clear()

                    row = {k: get_value(sample, k) for k in valid_keys}
                    if not schema_ready:
                        ensure_schema(conn, row)
                        schema_ready = True

                    insert_row(conn, row)
                    print(f"[{datetime.now().strftime('%H:%M:%S')}] {row}", flush=True)
        except KeyboardInterrupt:
            pass
        finally:
            proc.terminate()


if __name__ == "__main__":
    main()
