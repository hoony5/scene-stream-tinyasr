#!/usr/bin/env python3
# SPDX-License-Identifier: GPL-3.0-or-later
"""Explicit, pinned local installation of the separate TinyASR process."""
import argparse
from concurrent.futures import ThreadPoolExecutor
import gzip
import hashlib
import json
import os
from pathlib import Path
import platform
import shutil
import subprocess
import sys
import tempfile
import time
import urllib.request
import urllib.parse
import wave

HERE = Path(__file__).resolve().parent
MANIFEST = HERE / "artifacts.json"
WORKER_FILES = ("Cargo.toml", "Cargo.lock", "src/main.rs")
EXE = "scene-tinyasr-worker" + (".exe" if os.name == "nt" else "")

def digest(p):
    with p.open("rb") as f:
        return hashlib.file_digest(f, "sha256").hexdigest() if hasattr(hashlib,"file_digest") else hash_stream(f)

def hash_stream(f):
    h=hashlib.sha256()
    for chunk in iter(lambda:f.read(65536),b""): h.update(chunk)
    return h.hexdigest()

def checked(p, spec):
    if p.is_symlink() or not p.is_file() or p.stat().st_size != spec["bytes"] or digest(p) != spec["sha256"]:
        raise ValueError("artifact mismatch: "+spec["path"])

class HTTPSRedirect(urllib.request.HTTPRedirectHandler):
    def redirect_request(self, req, fp, code, msg, headers, newurl):
        if urllib.parse.urlparse(newurl).scheme != "https":
            raise ValueError("non-HTTPS redirect rejected")
        return super().redirect_request(req,fp,code,msg,headers,newurl)

def python_download(p,spec):
    if urllib.parse.urlparse(spec["url"]).scheme!="https": raise ValueError("HTTPS required")
    opener=urllib.request.build_opener(HTTPSRedirect())
    deadline=time.monotonic()+180
    total=0
    with opener.open(spec["url"],timeout=30) as stream,p.open("xb") as out:
        while chunk:=stream.read(65536):
            total+=len(chunk)
            if total>spec["bytes"] or time.monotonic()>deadline: raise ValueError("download exceeds size or time limit")
            out.write(chunk)

def download(root,spec):
    p=root/spec["path"]; p.parent.mkdir(parents=True,exist_ok=True)
    if shutil.which("curl"):
        subprocess.run(["curl","--fail","--silent","--show-error","--location","--proto","=https",
                        "--proto-redir","=https","--max-time","180","--max-filesize",str(spec["bytes"]),
                        "--output",str(p),spec["url"]],check=True,timeout=190)
    else:
        python_download(p,spec)
    checked(p,spec)
    if "unpacked" in spec:
        u=spec["unpacked"]; out=root/u["path"]; count=0
        with gzip.open(p,"rb") as f,out.open("xb") as g:
            while chunk:=f.read(65536):
                count+=len(chunk)
                if count>u["bytes"]: raise ValueError("oversize model")
                g.write(chunk)
        checked(out,u)

def artifact_specs():
    return json.loads(MANIFEST.read_text(encoding="utf-8"))["artifacts"]

def identity():
    return {"manifest_sha256":digest(MANIFEST),"worker":{p:digest(HERE/"worker"/p) for p in WORKER_FILES},
            "platform":platform.system(),"machine":platform.machine()}

def verify(root):
    if root.is_symlink() or not root.is_dir(): raise ValueError("installation directory missing or symlink")
    receipt_path=root/"receipt.json"
    if receipt_path.is_symlink(): raise ValueError("symlink receipt")
    receipt=json.loads(receipt_path.read_text(encoding="utf-8"))
    if receipt["identity"]!=identity(): raise ValueError("installation revision or platform mismatch")
    for spec in artifact_specs():
        checked(root/spec["path"],spec)
        if "unpacked" in spec: checked(root/spec["unpacked"]["path"],spec["unpacked"])
    for name,sha in receipt["identity"]["worker"].items():
        p=root/"worker"/name
        if p.is_symlink() or digest(p)!=sha: raise ValueError("worker source mismatch")
    checked(root/"bin"/EXE,receipt["executable"])
    return receipt

def install(root,allow_download):
    if root.exists() or root.is_symlink(): return verify(root)
    if not allow_download: raise ValueError("missing installation; use --download explicitly")
    if platform.system() not in ("Darwin","Linux","Windows"): raise ValueError("unsupported OS")
    if root.is_relative_to(HERE/"worker"): raise ValueError("install root cannot be inside worker source")
    root.parent.mkdir(parents=True,exist_ok=True)
    # New, private sibling staging directory. No overwriting existing installations.
    lock=root.parent/(root.name+".install-lock")
    with lock.open("x") as lease:
        lease.write(str(os.getpid()));lease.flush()
        try:
            if root.exists(): raise ValueError("installation appeared during staging")
            with tempfile.TemporaryDirectory(prefix=".tinyasr-stage-",dir=root.parent) as folder:
                stage=Path(folder)/"install";stage.mkdir()
                with ThreadPoolExecutor(max_workers=6) as pool:
                    list(pool.map(lambda s:download(stage,s),artifact_specs()))
                shutil.copytree(HERE/"worker",stage/"worker",ignore=shutil.ignore_patterns("target"))
                subprocess.run(["cargo","build","--release","--locked","--offline","--manifest-path",str(stage/"worker/Cargo.toml"),"--target-dir",str(stage/"worker/target")],
                               check=True,timeout=600)
                (stage/"bin").mkdir()
                shutil.copy2(stage/"worker/target/release"/EXE,stage/"bin"/EXE)
                exe=stage/"bin"/EXE
                receipt={"identity":identity(),"executable":{"path":"bin/"+EXE,"bytes":exe.stat().st_size,"sha256":digest(exe)}}
                (stage/"receipt.json").write_text(json.dumps(receipt,indent=2),encoding="utf-8")
                verify(stage)
                if root.exists(): raise ValueError("refusing overwrite")
                stage.rename(root)
        finally:
            # Windows cannot remove an open file; close before unlinking.
            lease.close();lock.unlink()
    return verify(root)

def transcribe(root,wav):
    verify(root)
    with wave.open(str(wav),"rb") as f:
        if (f.getframerate(),f.getnchannels(),f.getsampwidth(),f.getcomptype())!=(16000,1,2,"NONE"):
            raise ValueError("expected 16 kHz mono PCM16 WAV")
        n=f.getnframes()
        if not 0<n<=160000: raise ValueError("expected audio duration >0 and <=10s")
        pcm=f.readframes(n)
        if len(pcm)!=2*n: raise ValueError("truncated WAV")
    proc=subprocess.run([str(root/"bin"/EXE),str(root/"models/ko.tzf"),str(root/"models/silero_vad.onnx")],
                        input=pcm,capture_output=True,check=True,timeout=60)
    text=proc.stdout.decode("utf-8",errors="strict").strip()
    if not text or len(text.encode("utf-8"))>4096: raise ValueError("invalid transcript")
    return text

def main():
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument("--root",type=Path,default=HERE/".install")
    group=p.add_mutually_exclusive_group()
    group.add_argument("--download",action="store_true")
    group.add_argument("--wav",type=Path)
    a=p.parse_args()
    # Absolute path without resolving a symlink at the final component.
    root=Path(os.path.abspath(a.root))
    try:
        if a.wav: sys.stdout.buffer.write((transcribe(root,a.wav)+"\n").encode("utf-8"))
        else: print(json.dumps(install(root,a.download),ensure_ascii=True))
    except (OSError,ValueError,KeyError,subprocess.SubprocessError,EOFError) as e:
        print("TinyASR:",str(e),file=sys.stderr);return 1
    return 0
if __name__=="__main__":
    raise SystemExit(main())
