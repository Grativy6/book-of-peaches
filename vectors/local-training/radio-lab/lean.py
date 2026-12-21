"""Replay the two fixed Lean arithmetic files with the existing toolchain."""
import hashlib
import os
from pathlib import Path
import shutil
import subprocess
import sys
import tempfile

HERE = Path(__file__).resolve().parent


def main():
    subprocess.run([sys.executable, "-B", HERE/"check.py"],check=True)
    jobs = {"Order": ["counts","crossing","tie"],
            "Cross": ["recover","ordering","measured","both_directions","window_limit"]}
    for tag,names in jobs.items():
        with tempfile.TemporaryDirectory(prefix="radio-proof-") as name:
            folder = Path(name)
            shutil.copyfile(HERE/(tag+".lean"), folder/(tag+".lean"))
            env = dict(os.environ,LEAN_PATH=name)

            def run(*args, stdout=subprocess.PIPE):
                return subprocess.run(args,cwd=folder,env=env,check=True,stdout=stdout).stdout

            print(run("lean","--version").decode().strip())
            report=run("lean","-DwarningAsError=true","-o",tag+".olean",tag+".lean").decode()
            print(report.strip())
            full=["Radio"+tag+"."+s for s in names]
            with (folder/"proof.ndjson").open("xb") as f:
                run("leanexport",tag,"--",*full,stdout=f)
            raw=(folder/"proof.ndjson").read_bytes()
            print(tag,hashlib.sha256(raw).hexdigest())
            a=run("leanchecker","--from-export","proof.ndjson").decode()
            b=run("lean4lean","-v","--import","proof.ndjson").decode()
            if "Lean default kernel accepts" not in a or not all("adding thmDecl "+k in b for k in full):
                raise ValueError(tag+" missing results")
            if raw!=(folder/"proof.ndjson").read_bytes():
                raise ValueError("Export changed")
            print(a.strip(),b.splitlines()[-1],len(full),"named results")


if __name__=="__main__":
    main()
