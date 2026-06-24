import os, shutil, subprocess

def generate_fir(path: str) -> tuple[str, str | None]:
    binary = os.environ.get("FLANG_BIN", "flang-new")
    if not shutil.which(binary): return "", "flang-new not found; source-level analysis used"
    try:
        run=subprocess.run([binary, "-fc1", "-emit-fir", path], text=True, capture_output=True, timeout=30)
        return run.stdout, (run.stderr or None) if run.returncode else None
    except Exception as exc: return "", str(exc)
