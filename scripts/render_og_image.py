#!/usr/bin/env python3
"""Regera docs/og-image.png a partir de scripts/og-image.html.

O cartão é 1200x630. Precisa do Google Chrome ou do Chromium no PATH.
As fontes Red Hat ficam em scripts/fonts/ (SIL OFL).
No GitHub, o workflow .github/workflows/og-image.yml roda este script em
todo PR que muda a imagem e grava o PNG no branch do PR.
"""
import shutil
import struct
import subprocess
import sys
import tempfile
import time
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
HTML = ROOT / "scripts" / "og-image.html"
OUT = ROOT / "docs" / "og-image.png"


def find_browser():
    for name in ("google-chrome", "google-chrome-stable", "chromium", "chromium-browser"):
        found = shutil.which(name)
        if found:
            return found
    sys.exit("Chrome ou Chromium não encontrado no PATH")


def png_size(path):
    with open(path, "rb") as handle:
        if handle.read(8) != b"\x89PNG\r\n\x1a\n":
            return None
        handle.read(4)
        if handle.read(4) != b"IHDR":
            return None
        return struct.unpack(">II", handle.read(8))


def main():
    browser = find_browser()
    with tempfile.TemporaryDirectory() as tmp:
        shot = Path(tmp) / "og-image.png"
        cmd = [
            browser,
            "--headless=new",
            "--disable-gpu",
            "--no-sandbox",
            "--hide-scrollbars",
            "--force-device-scale-factor=1",
            "--window-size=1200,630",
            "--default-background-color=0F1E36",
            "--virtual-time-budget=4000",
            "--timeout=8000",
            f"--screenshot={shot}",
            HTML.as_uri(),
        ]
        proc = subprocess.Popen(cmd, stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)
        deadline = time.time() + 20
        size = None
        while time.time() < deadline:
            if shot.exists() and shot.stat().st_size > 1000:
                before = shot.stat().st_size
                size = png_size(shot)
                time.sleep(0.25)
                if size == (1200, 630) and shot.stat().st_size == before:
                    break
                size = None
            if proc.poll() is not None and shot.exists():
                size = png_size(shot)
                break
            time.sleep(0.15)
        if proc.poll() is None:
            proc.terminate()
            try:
                proc.wait(timeout=3)
            except subprocess.TimeoutExpired:
                proc.kill()
        if size != (1200, 630):
            sys.exit("o Chrome não gravou um PNG de 1200x630")
        width, height = size
        shutil.copyfile(shot, OUT)
    print(f"escreveu {OUT.relative_to(ROOT)} ({width}x{height})")


if __name__ == "__main__":
    main()
