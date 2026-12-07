"""Shared offline test fixture helpers."""

import os
from pathlib import Path
import shutil

_IMMUTABLE_EXTS = {'.jpg', '.jpeg', '.png'}


def _copy_or_link(src, dst, *, follow_symlinks=True):
    if Path(src).suffix.lower() in _IMMUTABLE_EXTS:
        try:
            os.link(src, dst)
            return dst
        except OSError:
            pass
    return shutil.copy2(src, dst, follow_symlinks=follow_symlinks)


def copy_data_tree(src: Path, dst: Path) -> None:
    """Copy a data directory into a temp fixture, hardlinking immutable image scans."""
    shutil.copytree(src, dst, copy_function=_copy_or_link)
