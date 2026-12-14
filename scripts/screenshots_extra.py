#!/usr/bin/env python3
"""Screenshots that need interaction, matching docs/screenshots/{palette,terminal}.webp (1440x900).

usage: LAC_URL=http://127.0.0.1:8000 LAC_USER=admin LAC_PASS=... .venv/bin/python scripts/screenshots_extra.py OUTDIR [palette] [terminal]

  palette   ko/light: dashboard, Ctrl+K, type "권한" (pages + command-guide hits)  -> palette-ko-light-1440.png
  terminal  en/dark: web terminal, re-auth with LAC_PASS, run id / uname -sr / ls -l / systemctl is-active ssh
                                                                                  -> terminal-en-dark-1440.png
Same env as scripts/screenshots.py (LAC_URL, LAC_USER, LAC_PASS; WAIT = ms to let pages settle).
"""
import os
import sys
from pathlib import Path

from playwright.sync_api import sync_playwright

sys.path.insert(0, str(Path(__file__).resolve().parent))
from screenshots import PASS, URL, login  # noqa: E402

W, H = 1440, 900
WAIT = int(os.environ.get("WAIT", "1800"))
TERM_CMD = "id; uname -sr; ls -l --color=always /etc/os-release; systemctl is-active ssh"


def shot_palette(page, out):
    page.goto(f"{URL}/#/dashboard")
    page.wait_for_timeout(WAIT)
    page.keyboard.press("Control+k")
    page.wait_for_function("() => document.activeElement === document.querySelector('.palette input')")
    page.keyboard.type("권한")
    # wait for the command-guide hits (monospace labels), loaded asynchronously from /api/guide
    page.wait_for_function("() => document.querySelector('.palette input').value === '권한'"
                           " && document.querySelector('.palette .p-item span.mono')", timeout=10000)
    page.wait_for_timeout(600)
    path = out / f"palette-ko-light-{W}.png"
    page.screenshot(path=str(path))
    return path


def shot_terminal(page, out):
    page.goto(f"{URL}/#/terminal")
    pw = page.wait_for_selector("input[type=password]")
    pw.fill(PASS)
    page.click("form button[type=submit]")
    page.wait_for_selector(".xterm-rows")
    # wait for the shell prompt, then type the command
    page.wait_for_function("() => /[$#]\\s*$/m.test(document.querySelector('.xterm-rows').innerText)", timeout=15000)
    page.wait_for_timeout(500)
    page.keyboard.type(TERM_CMD)
    page.keyboard.press("Enter")
    # systemctl is-active prints one word on its own line; then the prompt comes back
    page.wait_for_function("""() => {
        const lines = document.querySelector('.xterm-rows').innerText.split('\\n').map(s => s.trim()).filter(Boolean);
        const i = lines.findIndex(l => /^(active|inactive|failed|activating|deactivating|unknown)$/.test(l));
        return i >= 0 && i < lines.length - 1 && /[$#]$/.test(lines[lines.length - 1]);
    }""", timeout=15000)
    page.wait_for_timeout(800)
    path = out / f"terminal-en-dark-{W}.png"
    page.screenshot(path=str(path))
    return path


SHOTS = {"palette": ("ko", "light", shot_palette), "terminal": ("en", "dark", shot_terminal)}


def main():
    if len(sys.argv) < 2:
        raise SystemExit(__doc__)
    out = Path(sys.argv[1])
    out.mkdir(parents=True, exist_ok=True)
    names = sys.argv[2:] or list(SHOTS)
    unknown = [n for n in names if n not in SHOTS]
    if unknown:
        raise SystemExit(f"unknown shot(s): {', '.join(unknown)}; choose from {', '.join(SHOTS)}")
    errors = []
    with sync_playwright() as p:
        b = p.chromium.launch()
        for name in names:
            lang, theme, fn = SHOTS[name]
            ctx = b.new_context(viewport={"width": W, "height": H}, locale="ko-KR" if lang == "ko" else "en-US")
            page = ctx.new_page()
            page.on("pageerror", lambda e, n=name: errors.append(f"{n}: {e}"))
            page.on("console", lambda m, n=name: m.type == "error" and errors.append(f"{n} console {m.text}"))
            login(page, lang, theme)
            print("saved", fn(page, out))
            ctx.close()
        b.close()
    for e in errors:
        print("ERROR", e)
    print(f"{len(errors)} errors; screenshots in {out}")
    if errors:
        raise SystemExit(1)


if __name__ == "__main__":
    main()
