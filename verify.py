#!/usr/bin/env python3
# SPDX-License-Identifier: GPL-3.0-or-later
"""Independent local smoke test with a known, synthetic Korean read-only command."""
import argparse
import hashlib
import json
from pathlib import Path
import platform
import statistics
import subprocess
import sys
import tempfile
import time
import unicodedata
import wave
import setup

EXPECTED="화면 상태 알려줘"

def norm(s):
    return "".join(c for c in unicodedata.normalize("NFC",s) if c.isalnum()).casefold()

def distance(a,b):
    prev=list(range(len(b)+1))
    for i,x in enumerate(a,1):
        row=[i]
        for j,y in enumerate(b,1):
            row.append(min(row[-1]+1,prev[j]+1,prev[j-1]+(x!=y)))
        prev=row
    return prev[-1]

def run_wav(root,wav):
    t=time.perf_counter()
    r=subprocess.run([sys.executable,str(setup.HERE/"setup.py"),"--root",str(root),"--wav",str(wav)],
                     capture_output=True,check=True,timeout=90)
    return r.stdout.decode("utf-8").strip(),round((time.perf_counter()-t)*1000,2)

def check_smoke(root,wav,core):
    with tempfile.TemporaryDirectory(prefix="tinyasr-verify-") as folder:
        d=Path(folder)
        # Independently generated read-only registry; no permission-bearing commands.
        config=d/"runtime.json"; intents=d/"intents.json"
        config.write_text(json.dumps({"commands":{"scene.stats":{"op":"scene.stats","params":{}}},
                         "recipes":{},"triggers":[],"allow":["scene.stats"],"autonomous":[]}),encoding="utf-8")
        intents.write_text(json.dumps([{"command":"scene.stats","pattern":EXPECTED}]),encoding="utf-8")
        text,ms=run_wav(root,wav)
        assert norm(text)==norm(EXPECTED),repr(text)
        q=subprocess.run([str(core.resolve()),"assist","--text",text,"--",str(config),"--intents",str(intents)],
                         capture_output=True,check=True,timeout=30)
        rows=[json.loads(l) for l in q.stdout.splitlines()]
        assert any(r.get("state")=="verified" and r.get("model_calls")==0 for r in rows),rows
        assert rows[-1].get("session_closed") is True,rows
        bad=subprocess.run([str(root/"bin"/setup.EXE),str(root/"models/ko.tzf"),str(root/"models/silero_vad.onnx")],
                           input=b"abc",capture_output=True,timeout=10)
        assert bad.returncode!=0 and not bad.stdout
        missing=d/"absent"
        q=subprocess.run([sys.executable,str(setup.HERE/"setup.py"),"--root",str(missing)],
                         capture_output=True,timeout=10)
        assert q.returncode!=0 and not missing.exists()
        malformed=d/"bad.wav"
        with wave.open(str(malformed),"wb") as f:
            f.setnchannels(1);f.setsampwidth(2);f.setframerate(8000);f.writeframes(b"\0\0"*8)
        q=subprocess.run([sys.executable,str(setup.HERE/"setup.py"),"--root",str(root),"--wav",str(malformed)],capture_output=True,timeout=30)
        assert q.returncode!=0 and not q.stdout
        # Check a deliberately corrupted copy of a tiny pinned file, not the valid install.
        spec=next(s for s in setup.artifact_specs() if s["path"]=="tinyasr/LICENSE")
        corrupt=d/"corrupt"; data=(root/spec["path"]).read_bytes()
        corrupt.write_bytes(bytes([data[0]^1])+data[1:])
        try: setup.checked(corrupt,spec)
        except ValueError: pass
        else: raise AssertionError("corrupt hash accepted")
        return {"fixture_sha256":hashlib.sha256(wav.read_bytes()).hexdigest(),"expected":EXPECTED,
                "text":text,"cer":0,"elapsed_ms":ms,"core":"verified","session_closed":True,
                "model_calls":0,"negative_checks":{"odd_pcm":"rejected","missing_without_download":"rejected",
                "wrong_wav_rate":"rejected","corrupted_artifact_hash":"rejected"}}

def dataset(root,labels,pcm_dir):
    cases=json.loads(labels.read_text(encoding="utf-8")); rows=[]
    with tempfile.TemporaryDirectory(prefix="tinyasr-eval-") as folder:
        for name,v in sorted(cases.items()):
            if not name.endswith("-clean"): continue
            data=(pcm_dir/(name+".raw")).read_bytes()
            assert hashlib.sha256(data).hexdigest()==v["pcm_sha"]
            wav=Path(folder)/"fixture.wav"
            with wave.open(str(wav),"wb") as f:
                f.setnchannels(1);f.setsampwidth(2);f.setframerate(16000);f.writeframes(data)
            text,ms=run_wav(root,wav)
            ref=norm(v["reference"]); error=distance(ref,norm(text))
            rows.append({"case":name,"pcm_sha256":v["pcm_sha"],"errors":error,"reference_chars":len(ref),"elapsed_ms":ms})
    assert rows
    errors=sum(r["errors"] for r in rows); chars=sum(r["reference_chars"] for r in rows)
    return {"cases":rows,"errors":errors,"reference_chars":chars,"cer":errors/chars,
            "median_ms":statistics.median(r["elapsed_ms"] for r in rows)}

def main():
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument("--root",type=Path,default=setup.HERE/".install")
    p.add_argument("--wav",type=Path,required=True)
    p.add_argument("--core",type=Path,required=True)
    p.add_argument("--cases",type=Path);p.add_argument("--pcm-dir",type=Path)
    a=p.parse_args()
    if bool(a.cases)!=bool(a.pcm_dir):p.error("--cases and --pcm-dir must be given together")
    root=a.root.absolute()
    receipt=setup.verify(root)
    result={"system":platform.system(),"machine":platform.machine(),"python":platform.python_version(),
            "receipt":receipt,"smoke":check_smoke(root,a.wav,a.core)}
    if a.cases: result["clean_dataset"]=dataset(root,a.cases,a.pcm_dir)
    print(json.dumps(result,ensure_ascii=True,indent=2))
if __name__=="__main__":main()
