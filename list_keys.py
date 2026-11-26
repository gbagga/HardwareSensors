import plistlib
import subprocess
import sys

DEFAULT_SAMPLERS = ["smc", "cpu_power", "gpu_power", "thermal"]


def check_powermetrics():
    try:
        res = subprocess.run(
            ["sudo", "powermetrics", "--help"], capture_output=True, timeout=5
        )
        if res.returncode != 0:
            sys.exit("Error: powermetrics failed.")
    except Exception:
        sys.exit("Error: powermetrics or sudo is unavailable.")


def get_supported_samplers(requested):
    supported = []
    for s in requested:
        res = subprocess.run(
            ["sudo", "powermetrics", "--samplers", s, "-i", "1", "-n", "1"],
            capture_output=True,
            timeout=5,
        )
        if res.returncode == 0:
            supported.append(s)
    if not supported:
        sys.exit("Error: No supported samplers found.")
    return supported


def extract_keys(obj, prefix=""):
    keys = []
    if isinstance(obj, dict):
        for k, v in obj.items():
            path = f"{prefix}.{k}" if prefix else str(k)
            if isinstance(v, dict):
                keys.extend(extract_keys(v, path))
            elif not isinstance(v, list):
                keys.append(path)
    return keys


# get_available_keys returns all the keys for the samplers specified,
# except for some complex keys which require human editing of keys made of deep level dictionaries
def get_available_keys(requested=None):
    check_powermetrics()
    samplers = get_supported_samplers(requested or DEFAULT_SAMPLERS)
    cmd = [
        "sudo",
        "powermetrics",
        "--samplers",
        ",".join(samplers),
        "--format",
        "plist",
        "-i",
        "1",
        "-n",
        "1",
    ]
    cmd_res = subprocess.check_output(cmd, timeout=10).rstrip(b"\x00")
    data = plistlib.loads(cmd_res)
    return samplers, set(extract_keys(data))


if __name__ == "__main__":
    raw_arg = sys.argv[1] if len(sys.argv) > 1 else ""
    req = [s.strip() for s in raw_arg.split(",") if s.strip()]
    samplers, keys = get_available_keys(req)
    for k in sorted(keys):
        print(k)
