"""Validate and extract a consolidated map source archive into a new directory."""
import pathlib
import shutil
import stat
import sys
import zipfile

MAX_FILES = 5000
MAX_BYTES = 250 * 1024 * 1024
REQUIRED = {"index.html", "netlify.toml", "RELEASE_VERSION.json", "scripts/stage-public.js", "scripts/verify-public.js", "android/app/build.gradle"}

def extract(archive, destination):
    destination = pathlib.Path(destination)
    with zipfile.ZipFile(archive) as z:
        entries = z.infolist()
        if not entries or len(entries) > MAX_FILES or sum(i.file_size for i in entries) > MAX_BYTES:
            raise ValueError("Archive exceeds import limits")
        seen = set()
        files = set()
        for i in entries:
            name = i.filename.rstrip("/")
            parts = name.split("/")
            if not name or any(p in {"", ".", ".."} for p in parts) or "\\" in name or ":" in name or any(ord(c) < 32 for c in name):
                raise ValueError("Unsafe path: " + repr(name))
            if any(p.lower() in {".git", ".gitmodules", ".gitconfig", "node_modules", "__pycache__"} or (p.lower().startswith(".env") and p != ".env.example") for p in parts) or name.lower().endswith((".jks", ".keystore", ".p12", ".pfx", ".apk", ".aab", ".pem", ".key")) or parts[0] in {"imported-ci", "dist"}:
                raise ValueError("Forbidden path: " + name)
            mode = stat.S_IFMT(i.external_attr >> 16)
            if mode not in (0, stat.S_IFREG, stat.S_IFDIR) or i.flag_bits & 1:
                raise ValueError("Special or encrypted entry: " + name)
            key = name.casefold()
            if key in seen:
                raise ValueError("Duplicate path: " + name)
            seen.add(key)
            if not i.is_dir():
                files.add(name)
        if not REQUIRED.issubset(files) or not any(p.startswith("assets/") for p in files) or not any(p.startswith("tests/") and p.endswith(".test.js") for p in files):
            raise ValueError("Not a complete map source package; missing: " + str(REQUIRED - files))
        destination.mkdir(parents=True, exist_ok=False)
        for i in entries:
            target = destination.joinpath(*i.filename.rstrip("/").split("/"))
            if i.is_dir():
                target.mkdir(parents=True, exist_ok=True)
            else:
                target.parent.mkdir(parents=True, exist_ok=True)
                with z.open(i) as src, target.open("xb") as out:
                    shutil.copyfileobj(src, out)
                if (i.external_attr >> 16) & stat.S_IXUSR:
                    target.chmod(0o755)
        print(f"Validated {len(files)} source files ({sum(i.file_size for i in entries):,} bytes)")

if __name__ == "__main__":
    if len(sys.argv) != 3:
        raise SystemExit("Usage: import-map-zip.py ARCHIVE NEW_DIRECTORY")
    extract(sys.argv[1], sys.argv[2])
