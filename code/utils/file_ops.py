# Utility for safe file operations
import shutil
from pathlib import Path
import os

def safe_copy(src: Path, dst: Path):
    if dst.exists():
        raise FileExistsError(f"Destination already exists: {dst}")
    shutil.copy2(src, dst)

def set_permissions(path: Path, mode=0o640, owner=None, group=None):
    os.chmod(path, mode)
    # Optionally set owner/group if provided
    if owner or group:
        shutil.chown(path, user=owner, group=group)
