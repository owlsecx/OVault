# 🦉 OVault

<p align="center">
  <img src="https://img.shields.io/badge/Platform-Linux-0a0c10?style=flat-square"/>
  <img src="https://img.shields.io/badge/Category-OPass-blue?style=flat-square"/>
  <img src="https://img.shields.io/badge/License-Source_by_2027-red?style=flat-square"/>
  <img src="https://img.shields.io/badge/Part%20of-OwlSec%20Toolkit-7b5ea7?style=flat-square"/>
  <img src="https://img.shields.io/badge/Version-1.0-cyan?style=flat-square"/>
</p>

> **OVault** — Secure Password Manager

---

> ⚠️ **AUTHORISED USE ONLY** — Use only on systems you own or have explicit written permission to test. Unauthorised use is illegal.

---

## 📌 Overview

OVault is an offline desktop password manager. Entries are kept in a local vault encrypted with AES-256-GCM, with the key derived from your master password using Argon2id (or PBKDF2 as a fallback). It includes a password generator, TOTP codes, password history, a vault security audit, automatic backups, auto-lock and clipboard clearing, and encrypted export and import. Nothing leaves your machine.

---

## ✨ Features

- AES-256-GCM encryption with an Argon2id / PBKDF2 key derivation
- Password generator and TOTP code support
- Password history and favourites for each entry
- Vault security audit for weak, reused and old passwords
- Auto-lock after idle time and automatic clipboard clearing
- Automatic vault backups and change of master password
- Encrypted export and import (with a separate export password) and CSV export
- Keyboard shortcuts (Ctrl+N new, Ctrl+E edit, Ctrl+C copy password, Ctrl+U copy user) and an offline --self-test

---

## ⚙️ Requirements

- **Linux**
- **No Python installation needed** — runs as a standalone executable
- A graphical desktop session (X11 or Wayland)

---

## 🚀 Usage

```bash
./OVault
./OVault --self-test
```

---

## 📦 Part of OwlSec Toolkit

This tool is part of the **OwlSec** suite — a collection of 275+ security and privacy tools.

🔗 [owlsec.org](https://owlsec.org)

---

## ©️ License

© 2026 Owlsec LLC. All rights reserved — source will be published by 1 January 2027.

*Tools are distributed as pre-built executables until their source is published, by 1 January 2027 at the latest.*

---

## 🔍 Verification & Transparency

This tool is a pre-built executable until its source is published. These files let you see exactly what is inside it,
without the source:

- [`SBOM.cdx.json`](SBOM.cdx.json) — CycloneDX inventory: SHA-256 of this
  binary, bundled CPython version, and every bundled library with its exact
  version and license. Feed it to Grype, Trivy or Dependency-Track to audit
  our dependencies for CVEs yourself.
- [`THIRD-PARTY-NOTICES.md`](THIRD-PARTY-NOTICES.md) — the full license text
  of every third-party component, extracted from this binary.

**No telemetry, no analytics, no licence check-in.** This tool does not phone
home. Verify that claim yourself:

```bash
sudo strace -f -e trace=network ./OVault --help   # watch every network call
firejail --net=none ./OVault --help               # deny the network entirely
```

Release signing, GPL compliance and vulnerability reporting:
[**TRUST.md**](https://github.com/owlsecx/owl-os/blob/main/TRUST.md)
