#!/usr/bin/env python3
"""
Remove password protection from every PDF under ./pdf-files (next to this script).

You must supply the open password for encrypted files (environment variable
PDF_PASSWORD, --password, or interactive prompt). Unencrypted PDFs are copied
without encryption to the output path.

Usage:
  PDF_PASSWORD=secret python remove_pdf_passwords.py
  python remove_pdf_passwords.py --password secret
  python remove_pdf_passwords.py --in-place --backup   # replace originals, keep .bak
"""

from __future__ import annotations

import argparse
import getpass
import os
import shutil
import sys
from pathlib import Path

from pypdf import PdfReader, PdfWriter


def script_dir() -> Path:
    return Path(__file__).resolve().parent


def pdf_files_dir() -> Path:
    return script_dir() / "pdf-files"


def strip_encryption(src: Path, password: str | None) -> PdfWriter:
    reader = PdfReader(str(src))
    if reader.is_encrypted:
        if not password:
            raise ValueError("PDF is encrypted; password required")
        # decrypt returns 0 on failure; 1 = user password, 2 = owner password
        if reader.decrypt(password) == 0:
            raise ValueError("Incorrect password")
    writer = PdfWriter()
    for page in reader.pages:
        writer.add_page(page)
    if reader.metadata:
        writer.add_metadata(reader.metadata)
    return writer


def main() -> int:
    parser = argparse.ArgumentParser(
        description="Remove passwords from PDFs in pdf-files/"
    )
    parser.add_argument(
        "--dir",
        type=Path,
        default=None,
        help="Folder containing PDFs (default: pdf-files next to this script)",
    )
    parser.add_argument(
        "--password",
        "-p",
        default=None,
        help="Open password for encrypted PDFs (avoid for sensitive shells)",
    )
    parser.add_argument(
        "--in-place",
        action="store_true",
        help="Overwrite each PDF instead of writing *_unlocked.pdf",
    )
    parser.add_argument(
        "--backup",
        action="store_true",
        help="With --in-place, rename original to .bak before writing",
    )
    args = parser.parse_args()

    folder = args.dir if args.dir is not None else pdf_files_dir()
    if not folder.is_dir():
        print(f"Not a directory: {folder}", file=sys.stderr)
        return 1

    pdfs = sorted(folder.glob("*.pdf"))
    if not pdfs:
        print(f"No PDF files in {folder}")
        return 0

    env_pw = os.environ.get("PDF_PASSWORD")
    password = args.password or env_pw

    need_any_password = False
    for p in pdfs:
        try:
            r = PdfReader(str(p))
            if r.is_encrypted:
                need_any_password = True
                break
        except Exception:
            need_any_password = True
            break

    if need_any_password and not password:
        password = getpass.getpass("PDF password (input hidden): ")

    errors: list[tuple[Path, str]] = []

    for src in pdfs:
        out_path: Path
        if args.in_place:
            out_path = src
        else:
            stem = src.stem
            if stem.endswith("_unlocked"):
                out_path = src
            else:
                out_path = src.with_name(f"{stem}_unlocked.pdf")

        tmp: Path | None = None
        try:
            writer = strip_encryption(src, password)
            if args.in_place and args.backup:
                bak = src.with_suffix(src.suffix + ".bak")
                shutil.copy2(src, bak)
            tmp = out_path.with_suffix(out_path.suffix + ".tmp")
            with open(tmp, "wb") as f:
                writer.write(f)
            tmp.replace(out_path)
            action = "updated" if args.in_place else "wrote"
            print(f"{action}: {out_path.name}")
        except Exception as e:
            errors.append((src, str(e)))
            if tmp is not None and tmp.exists():
                tmp.unlink()

    for src, msg in errors:
        print(f"ERROR {src.name}: {msg}", file=sys.stderr)

    return 1 if errors else 0


if __name__ == "__main__":
    raise SystemExit(main())
