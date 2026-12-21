<h1 align="center">🦉 OVault</h1>

<p align="center"><b>Secure Password Manager</b></p>

<p align="center">
  <img src="https://img.shields.io/badge/Platform-Linux-0a0a0a?style=flat-square&labelColor=b30000"/>
  <img src="https://img.shields.io/badge/Category-OPass-0a0a0a?style=flat-square&labelColor=b30000"/>
  <img src="https://img.shields.io/badge/License-GPL--3.0-0a0a0a?style=flat-square&labelColor=b30000"/>
  <img src="https://img.shields.io/badge/Python-3.8%2B-0a0a0a?style=flat-square&labelColor=b30000"/>
  <img src="https://img.shields.io/badge/Version-1.0-0a0a0a?style=flat-square&labelColor=b30000"/>
</p>

<p align="center"><a href="https://owlsec.org"><b>owlsec.org</b></a></p>

---

> ⚠️ **AUTHORISED USE ONLY** — Use only on systems you own or have explicit written permission to test. Unauthorised use is illegal.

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

- **Linux** with a desktop session (GUI); `--self-test` needs no display
- **Python 3.8+** with `tkinter` (on some distributions install the `python3-tk` package) and `cryptography`; `argon2-cffi`, `pyotp`, `pystray` and `Pillow` are optional

## 📥 Install

```bash
git clone https://github.com/owlsecx/OVault.git
cd OVault
pip install .          # installs the `OVault` command
# or run it without installing:
python3 -m ovault
```

## 🚀 Usage

```bash
OVault
OVault --self-test

# without installing:
python3 -m ovault --help
```

## 🗂️ Project layout

A Python package (`ovault/`): `change_master_dialog`, `constants`, `crypto`, `deps`, `entry_form`, `entry_point`, `generator_dialog`, `gui`, `lock_screen`, `password_utils`, `preferences_dialog`, `store`, `totp`, `ui`.

## 📦 Part of OwlSec Toolkit

275+ original security and privacy tools — [owlsec.org](https://owlsec.org).

## ©️ License

© 2026 Khaled.s.Haddad / Owlsec LLC — [GNU GPL-3.0](LICENSE).
