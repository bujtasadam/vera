"""Optional pre-push checks. Legacy mode: disabled by default, no behaviour change."""
import json, subprocess, sys
from pathlib import Path

def run_checks(project_dir, checks):
    """Run configured checks. Returns list of error strings, empty if ok."""
    errors = []
    root = Path(project_dir)
    for check in checks or []:
        kind = check.get("type")
        pattern = check.get("pattern", "**/*")
        if kind == "python-syntax":
            for f in root.glob(pattern):
                if f.suffix == ".py":
                    r = subprocess.run([sys.executable, "-m", "py_compile", str(f)], capture_output=True, text=True)
                    if r.returncode: errors.append(f"{f}: {r.stderr.strip()}")
        elif kind == "json-valid":
            for f in root.glob(pattern):
                if f.suffix == ".json":
                    try: json.loads(f.read_text(encoding="utf-8"))
                    except Exception as e: errors.append(f"{f}: {e}")
        elif kind == "command":
            cmd = check.get("command")
            if cmd:
                r = subprocess.run(cmd, shell=True, cwd=root, capture_output=True, text=True)
                if r.returncode: errors.append(f"{cmd}: {r.stderr.strip() or r.stdout.strip()}")
    return errors
