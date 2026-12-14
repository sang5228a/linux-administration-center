# Third-party notices

LAC itself is licensed under the Apache License 2.0 (see `LICENSE` and `NOTICE`). The following files are
bundled unmodified and keep their own licenses. The full license texts ship next to the files.

| Component | Files | License | License text |
|---|---|---|---|
| xterm.js + addon-fit | `lac/static/vendor/xterm.js`, `xterm.css`, `addon-fit.js` | MIT | `lac/static/vendor/LICENSE.xterm` |
| JetBrains Mono | `lac/static/vendor/fonts/JetBrainsMono-*.woff2` | SIL Open Font License 1.1 | `lac/static/vendor/fonts/LICENSE.JetBrainsMono.txt` |
| Pretendard | `lac/static/vendor/fonts/PretendardVariable.woff2` | SIL Open Font License 1.1 (Reserved Font Name "Pretendard") | `lac/static/vendor/fonts/LICENSE.Pretendard.txt` |

The OFL allows bundling the fonts with software; the fonts must not be sold by themselves, and a modified
version must not use the reserved font name. LAC does not modify them.

Python dependencies (FastAPI, Uvicorn, pyzipper, py7zr, Textual and their dependencies) are installed from PyPI
into `.venv` by `install.sh` and are not redistributed in this repository.
