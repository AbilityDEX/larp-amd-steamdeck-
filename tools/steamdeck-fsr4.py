#!/usr/bin/env python3
"""Stage a pinned experimental RDNA2 iGPU FSR runtime without touching baseline."""
import argparse, hashlib, io, pathlib, shutil, tempfile, urllib.request, zipfile
URL = "https://github.com/zgauthier2000/fsr4-shader-performance-overrides/releases/download/dll-2026-11-22/fsr4.1.2-igpu-cyboman-rdna2-2026-11-22.zip"
SHA = "882e92490c46a37f4a63b60897f794b2016020e69d9a41a35ca8cf1238bf917a"
DLL = "amd_fidelityfx_upscaler_dx12.dll"
p = argparse.ArgumentParser()
p.add_argument("install", type=pathlib.Path)
p.add_argument("--variant", default="lite-exact", help="Select archive member by path substring; use list to inspect")
a = p.parse_args()
root = a.install.expanduser().resolve()
src = root / "bin/fsr"
if not (src / "amd_fidelityfx_loader_dx12.dll").is_file():
    p.error("Original FidelityFX loader not found in bin/fsr")
with urllib.request.urlopen(URL, timeout=120) as response:
    data = response.read()
if hashlib.sha256(data).hexdigest() != SHA:
    p.error("Archive SHA256 mismatch")
with zipfile.ZipFile(io.BytesIO(data)) as z:
    names = [n for n in z.namelist() if n.lower().endswith("/"+DLL) or n.lower()==DLL]
    print("Available DLLs:", *names, sep="\n")
    if a.variant == "list":
        raise SystemExit(0)
    matches = [n for n in names if a.variant.lower() in n.lower()]
    if len(matches) != 1:
        p.error("Select a unique archive path using --variant")
    payload = z.read(matches[0])
if payload[:2] != b"MZ":
    p.error("Not a Windows executable image")
dst = root / "bin/fsr4-deck"
if dst.exists():
    p.error("fsr4-deck already exists; rename it before staging another variant")
with tempfile.TemporaryDirectory(dir=root / "bin") as tmp:
    stage = pathlib.Path(tmp) / "runtime"
    shutil.copytree(src, stage)
    (stage / DLL).write_bytes(payload)
    stage.rename(dst)
print("Staged", matches[0], "SHA256", hashlib.sha256(payload).hexdigest())
print("Replace only LARP_FSR_PATH in Steam launch options with:")
print("LARP_FSR_PATH='Z:" + str(dst).replace("/", "\\") + "' LARP_FSR_VERSION=4")
print("Check FSR context provider in run.log; FSR3 fallback is possible.")
print("Restore original LARP_FSR_PATH and remove LARP_FSR_VERSION to revert.")
