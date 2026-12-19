# pdf-unlock

Remove password protection from every PDF in a folder (e.g. bank e-statements), using [pypdf](https://pypi.org/project/pypdf/).

## Setup

```sh
python3 -m venv .venv
.venv/bin/pip install -r requirements.txt
```

## Usage

Put your PDFs in `pdf-files/` next to the script (or pass `--dir`), then:

```sh
# writes <name>_unlocked.pdf next to each file; prompts for the password
.venv/bin/python remove_pdf_passwords.py

# password via env var
PDF_PASSWORD=secret .venv/bin/python remove_pdf_passwords.py

# overwrite originals, keeping a .bak copy
.venv/bin/python remove_pdf_passwords.py --in-place --backup
```

Unencrypted PDFs are simply rewritten without encryption. `pdf-files/` and all PDFs are git-ignored so your documents never get committed.
