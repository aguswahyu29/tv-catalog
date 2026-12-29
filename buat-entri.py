#!/usr/bin/env python3
"""Buat satu entri catalog.json AWD TV Store dari file APK.

Cara pakai:
  python3 buat-entri.py --apk aplikasi.apk --name "Aplikasi Saya" \
      --type App --category Multimedia --description "Deskripsi singkat" \
      --device-types tv,phone \
      --apk-url https://github.com/USERNAME/REPO/releases/download/apps-v1/aplikasi.apk

Hasilnya dicetak sebagai JSON siap tempel ke dalam daftar "apps"
di catalog.json. Ukuran file dan SHA-256 dihitung otomatis dari APK.
Arsitektur dibaca dari folder lib/<abi>/ di dalam APK (tidak ada folder
lib = universal, architectures kosong). Kalau aapt2 ada di PATH (atau
diberi lewat --aapt), packageName, versionName, versionCode, minSdk,
dan targetSdk dibaca otomatis dari APK bila tidak diisi manual.
"""

import argparse
import datetime
import hashlib
import json
import pathlib
import re
import shutil
import subprocess
import sys
import zipfile


def slug(text: str) -> str:
    return re.sub(r"[^a-z0-9]+", "-", text.lower()).strip("-") or "aplikasi"


def baca_badging(aapt: str, apk: pathlib.Path) -> dict:
    try:
        out = subprocess.run(
            [aapt, "dump", "badging", str(apk)],
            capture_output=True, text=True, timeout=60,
        ).stdout
    except Exception:
        return {}
    hasil = {}
    m = re.search(
        r"package: name='([^']*)' versionCode='(\d+)' versionName='([^']*)'", out)
    if m:
        hasil["packageName"] = m.group(1)
        hasil["versionCode"] = int(m.group(2))
        hasil["versionName"] = m.group(3)
    m = re.search(r"(?:minSdkVersion|sdkVersion):'(\d+)'", out)
    if m:
        hasil["minSdk"] = int(m.group(1))
    m = re.search(r"targetSdkVersion:'(\d+)'", out)
    if m:
        hasil["targetSdk"] = int(m.group(1))
    return hasil


def baca_arsitektur(apk: pathlib.Path) -> list:
    """ABI dari folder lib/<abi>/ di APK; kosong berarti universal."""
    try:
        with zipfile.ZipFile(apk) as z:
            abis = sorted({
                nama.split("/")[1]
                for nama in z.namelist()
                if nama.startswith("lib/") and len(nama.split("/")) >= 3
                and nama.split("/")[1]
            })
        return abis
    except Exception:
        return []


def daftar_csv(text: str) -> list:
    return [bagian.strip() for bagian in text.split(",") if bagian.strip()]


def main() -> int:
    p = argparse.ArgumentParser(description="Buat entri catalog.json AWD TV Store dari APK")
    p.add_argument("--apk", required=True, help="Path file APK")
    p.add_argument("--name", default="", help="Nama aplikasi yang tampil di TV")
    p.add_argument("--id", default="", help="ID unik entri (bawaan: slug dari nama)")
    p.add_argument("--package", default="", help="packageName aplikasi")
    p.add_argument("--version-name", default="", help="Mis. 1.2.0")
    p.add_argument("--version-code", type=int, default=0, help="Angka versi, mis. 12")
    p.add_argument("--type", default="App", help="Tipe: App, Game, atau Tool")
    p.add_argument("--category", default="Other", help="Kategori, mis. Multimedia")
    p.add_argument("--description", default="", help="Deskripsi singkat")
    p.add_argument("--icon-url", default="", help="URL ikon PNG/JPG (boleh kosong)")
    p.add_argument("--apk-url", default="", help="URL unduh APK (GitHub Releases)")
    p.add_argument("--min-sdk", type=int, default=0, help="Android minimum (API level)")
    p.add_argument("--target-sdk", type=int, default=0, help="Target Android (API level)")
    p.add_argument("--architectures", default="",
                   help="ABI dipisah koma, mis. arm64-v8a,armeabi-v7a "
                        "(bawaan: dibaca dari APK; kosong = universal)")
    p.add_argument("--device-types", default="tv",
                   help="Perangkat dipisah koma: tv,phone,tablet")
    p.add_argument("--conflicts-with", default="",
                   help="packageName yang konflik, dipisah koma")
    p.add_argument("--updated-at", default=datetime.date.today().isoformat(),
                   help="Tanggal diperbarui, format YYYY-MM-DD")
    p.add_argument("--aapt", default=shutil.which("aapt2") or shutil.which("aapt") or "",
                   help="Path aapt2/aapt untuk membaca info APK otomatis")
    args = p.parse_args()

    apk = pathlib.Path(args.apk)
    if not apk.is_file():
        print(f"File APK tidak ditemukan: {apk}", file=sys.stderr)
        return 1

    info = baca_badging(args.aapt, apk) if args.aapt else {}

    digest = hashlib.sha256()
    with apk.open("rb") as f:
        for chunk in iter(lambda: f.read(1024 * 1024), b""):
            digest.update(chunk)

    nama = args.name or apk.stem
    entri = {
        "id": args.id or slug(nama),
        "name": nama,
        "packageName": args.package or info.get("packageName", ""),
        "versionName": args.version_name or info.get("versionName", ""),
        "versionCode": args.version_code or info.get("versionCode", 0),
        "type": args.type,
        "category": args.category,
        "description": args.description,
        "iconUrl": args.icon_url,
        "apkUrl": args.apk_url,
        "sizeBytes": apk.stat().st_size,
        "sha256": digest.hexdigest(),
        "minSdk": args.min_sdk or info.get("minSdk", 0),
        "targetSdk": args.target_sdk or info.get("targetSdk", 0),
        "architectures": daftar_csv(args.architectures) or baca_arsitektur(apk),
        "deviceTypes": [d.lower() for d in daftar_csv(args.device_types)],
        "conflictsWith": daftar_csv(args.conflicts_with),
        "updatedAt": args.updated_at,
    }
    print(json.dumps(entri, indent=2, ensure_ascii=False))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
