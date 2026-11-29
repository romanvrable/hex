#!/usr/bin/env python3
"""Writes latest.json and README.md for the Hex Bubble GitHub update channel."""

import datetime
import json
import os
import re
import sys


def main() -> None:
    out_dir = sys.argv[1]
    os.makedirs(out_dir, exist_ok=True)

    raw_lines = [
        line.strip()
        for line in os.environ.get("CHANGES_TEXT", "").splitlines()
        if line.strip()
    ]
    full_ver = os.environ["FULL_VER"]
    notes = [re.sub(r"^[0-9a-f]{7,12}\s+", "", line)[:200] for line in raw_lines[:6]]
    if not notes:
        notes = [f"Hex Bubble {full_ver}"]

    pub_date = datetime.datetime.now(datetime.timezone.utc).strftime("%Y-%m-%d")
    repo = os.environ["GITHUB_REPOSITORY"]
    tag = os.environ["TAG"]
    apk_name = os.environ["APK_NAME"]
    apk_url = f"https://github.com/{repo}/releases/download/{tag}/{apk_name}"
    size = int(os.environ["APK_SIZE"])
    sha = os.environ["APK_SHA"].lower()

    latest = {
        "versionCode": int(os.environ["BUILD_NUM"]),
        "versionName": full_ver,
        "version": os.environ["BASE_VER"],
        "minSdk": 31,
        "published": pub_date,
        "commit": os.environ["FULL_COMMIT"],
        "apk": {
            "url": apk_url,
            "size": size,
            "sha256": sha,
        },
        "notes": notes,
    }
    with open(os.path.join(out_dir, "latest.json"), "w", encoding="utf-8") as fh:
        json.dump(latest, fh, indent=2, ensure_ascii=False)
        fh.write("\n")

    readme = (
        f"# Hex Bubble for Android\n\n"
        f"**[Download Hex Bubble {full_ver}]({apk_url})** · "
        f"{size // 1_000_000} MB · Android 12+ · {pub_date}\n\n"
        f"- **App ID:** `io.github.romanvrable.hex` "
        f"(named **Hex Bubble** so it installs cleanly alongside Google Play Hex)\n"
        f"- **APK SHA-256:** `{sha}`\n"
        f"- **Signing Cert SHA-256:** `{os.environ['EXPECTED_CERT_SHA256']}`\n"
        f"- **Obtainium source URL:** `https://github.com/{repo}`\n"
    )
    with open(os.path.join(out_dir, "README.md"), "w", encoding="utf-8") as fh:
        fh.write(readme)


if __name__ == "__main__":
    main()
