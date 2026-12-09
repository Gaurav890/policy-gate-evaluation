#!/usr/bin/env python3
"""Install the pinned, unmodified IEEE Access template for local PDF rendering."""

from __future__ import annotations

import argparse
import hashlib
import io
import json
import os
from pathlib import Path, PurePosixPath
import re
import stat
import sys
from urllib.parse import urlsplit
from urllib.request import HTTPRedirectHandler, Request, build_opener
import zipfile


SOURCE_URL = "https://ieeeaccess.ieee.org/wp-content/uploads/2026/05/ACCESS_latex_template_20260513-1-1.zip"
ARCHIVE_SHA256 = "60c7efc9db8ac9e8bdb31c550ad4e03cb6f258a878ececc0bc690b6203e45a67"
MANIFEST_SHA256 = "a92c3d33e8e49285c7c4c2c6f2edfb28e80ac95ed23ade436ce865c93eb62139"
ARCHIVE_PREFIX = "ACCESS_latex_template_20260513/"
MAX_ARCHIVE_BYTES = 16 * 1024 * 1024
MAX_MEMBER_BYTES = 4 * 1024 * 1024
MAX_TOTAL_BYTES = 16 * 1024 * 1024
HERE = Path(__file__).resolve().parent


def digest(data: bytes) -> str:
    return hashlib.sha256(data).hexdigest()


def expected_files() -> dict[str, str]:
    raw = (HERE / "ieee_access_template.json").read_bytes()
    if digest(raw) != MANIFEST_SHA256:
        raise ValueError("Template manifest does not match the pinned manifest hash.")
    manifest = json.loads(raw)
    files = manifest["files_sha256"]
    if (manifest["source_url"] != SOURCE_URL
            or manifest["downloaded_archive_sha256"] != ARCHIVE_SHA256
            or len(files) != 47):
        raise ValueError("Unexpected template manifest source or file count.")
    for name, sha in files.items():
        if (PurePosixPath(name).name != name or "\\" in name
                or name in {".", ".."} or not re.fullmatch(r"[0-9a-f]{64}", sha)):
            raise ValueError("Unsafe path or invalid hash in template manifest.")
    return files


def check_existing(destination: Path, files: dict[str, str]) -> set[str]:
    present = set()
    for name, sha in files.items():
        path = destination / name
        if path.is_symlink():
            raise ValueError(f"Refusing template symlink: {path}")
        if path.exists():
            if not path.is_file() or digest(path.read_bytes()) != sha:
                raise ValueError(f"Refusing to overwrite a mismatching existing file: {path}")
            present.add(name)
    return present


class OfficialHTTPSRedirects(HTTPRedirectHandler):
    def redirect_request(self, req, fp, code, msg, headers, newurl):
        target = urlsplit(newurl)
        if (target.scheme != "https" or target.hostname != "ieeeaccess.ieee.org"
                or target.username or target.password or target.port not in {None, 443}):
            raise ValueError("Refusing a redirect outside the official HTTPS host.")
        return super().redirect_request(req, fp, code, msg, headers, newurl)


def read_archive(path: Path | None) -> bytes:
    if path is not None:
        if path.stat().st_size > MAX_ARCHIVE_BYTES:
            raise ValueError("Template archive exceeds the size limit.")
        raw = path.read_bytes()
    else:
        request = Request(SOURCE_URL, headers={"User-Agent": "PolicyGateEvaluation-template-fetch/1.0"})
        opener = build_opener(OfficialHTTPSRedirects())
        with opener.open(request, timeout=60) as response:
            raw = response.read(MAX_ARCHIVE_BYTES + 1)
    if len(raw) > MAX_ARCHIVE_BYTES:
        raise ValueError("Template archive exceeds the size limit.")
    if digest(raw) != ARCHIVE_SHA256:
        raise ValueError("Template archive checksum differs from the pinned official release.")
    return raw


def verified_members(raw: bytes, files: dict[str, str]) -> dict[str, bytes]:
    payload = {}
    with zipfile.ZipFile(io.BytesIO(raw)) as archive:
        members = {}
        for info in archive.infolist():
            path = PurePosixPath(info.filename)
            if (path.is_absolute() or ".." in path.parts or "\\" in info.filename
                    or info.filename in members):
                raise ValueError("Unsafe or duplicated path in template archive.")
            members[info.filename] = info
        if sum(info.file_size for info in members.values()) > MAX_TOTAL_BYTES:
            raise ValueError("Uncompressed template archive exceeds the size limit.")
        for name, sha in files.items():
            info = members.get(ARCHIVE_PREFIX + name)
            if (info is None or info.is_dir() or info.file_size > MAX_MEMBER_BYTES
                    or stat.S_ISLNK(info.external_attr >> 16)):
                raise ValueError(f"Missing or unsafe template member: {name}")
            data = archive.read(info)
            if digest(data) != sha:
                raise ValueError(f"Template member checksum differs: {name}")
            payload[name] = data
    return payload


def install(destination: Path, archive_path: Path | None = None) -> tuple[int, int]:
    files = expected_files()
    destination = destination.expanduser().absolute()
    if destination.is_symlink() or (destination.exists() and not destination.is_dir()):
        raise ValueError("Destination must be a directory, not a file or symlink.")
    present = check_existing(destination, files)
    if len(present) == len(files):
        return 0, len(present)
    payload = verified_members(read_archive(archive_path), files)
    destination.mkdir(parents=True, exist_ok=True)
    check_existing(destination, files)
    installed = 0
    for name, data in payload.items():
        path = destination / name
        try:
            descriptor = os.open(path, os.O_WRONLY | os.O_CREAT | os.O_EXCL, 0o644)
        except FileExistsError:
            if path.is_symlink() or not path.is_file() or digest(path.read_bytes()) != files[name]:
                raise ValueError(f"Existing file changed during installation: {path}") from None
        else:
            with os.fdopen(descriptor, "wb") as output:
                output.write(data)
            installed += 1
    check_existing(destination, files)
    return installed, len(files) - installed


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--destination", type=Path, default=HERE,
                        help="Template directory (default: this script's directory).")
    parser.add_argument("--archive", type=Path,
                        help="Use an already downloaded copy of the exact official ZIP.")
    args = parser.parse_args()
    try:
        installed, retained = install(args.destination, args.archive)
    except (OSError, ValueError, KeyError, zipfile.BadZipFile) as exc:
        print(f"Template installation failed: {exc}", file=sys.stderr)
        return 1
    print(f"Verified all 47 publisher files: installed {installed}, retained {retained} unchanged.")
    print("Publisher terms and embedded notices apply; these files are not project MIT code.")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
