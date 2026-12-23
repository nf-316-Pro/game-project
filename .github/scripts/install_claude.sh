#!/usr/bin/env bash
# Claude Code dasturini rasmiy manzildan yuklaydi, checksum'ini tekshiradi va PATH'ga qo'shadi.
#
# Versiyani yangilash: VERSION va SHA256 ni o'zgartiring. SHA256 manbasi — shu versiyaning
# manifest.json fayli, "linux-x64" qismi. Uning imzosini tekshirish yo'riqnomasi:
# https://code.claude.com/docs/en/setup#binary-integrity-and-code-signing
set -euo pipefail

VERSION="2.1.352"
SHA256="8bc94a846d365351c589c3e249b3c15de0f4fa7b17e32b903ad137d9cfdfa2fa"

mkdir -p "$RUNNER_TEMP/claude-bin"
cd "$RUNNER_TEMP/claude-bin"
curl --fail --silent --show-error --location --retry 3 --output claude \
  "https://downloads.claude.ai/claude-code-releases/${VERSION}/linux-x64/claude"
# Checksum mos kelmasa, skript shu yerda to'xtaydi.
echo "${SHA256}  claude" | sha256sum --check
chmod +x claude
echo "$RUNNER_TEMP/claude-bin" >> "$GITHUB_PATH"
