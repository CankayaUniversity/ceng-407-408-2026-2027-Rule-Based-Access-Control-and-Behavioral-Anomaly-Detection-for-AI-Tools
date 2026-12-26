import csv, json, operator, time, uuid, sys
from pathlib import Path
from datetime import datetime, timezone

ROOT = Path(__file__).resolve().parent
POLICY = ROOT / "policy.json"
import os
from ledger import append
ACTOR=os.environ.get("DEMO_ACTOR","CLI")
if ACTOR not in ("USR-001","ADM-001","CLI"): ACTOR="Unknown"
from catalog import TOOLS,CUSTOM,KINDS
OPS = {"+":operator.add, "-":operator.sub, "*":operator.mul, "/":operator.truediv}
SESSION = uuid.uuid4().hex[:12]
shared = Path.home() / "Desktop" / "mcp-behavioral-anomaly-detection/.venv/Lib/site-packages"
if shared.is_dir():
    sys.path.append(str(shared))

def rules():
    try:
        data = json.loads(POLICY.read_text(encoding="utf-8-sig"))
        if isinstance(data, dict) and all(k in TOOLS and v in ("ALLOW","DENY") for k,v in data.items()):
            return data
    except (ValueError,OSError):
        pass
    return {}

def check(tool, args):
    permission=rules().get(tool)
    if tool not in TOOLS or permission!="ALLOW":
        return "Explicit denial" if permission=="DENY" else "Default denial"
    if tool == "calculator":
        a,b,op = args
        if not all(type(x) in (int,float) and -1e6 <= x <= 1e6 for x in (a,b)):
            return "Invalid number"
        if not isinstance(op,str) or op not in OPS or (op == "/" and b == 0):
            return "Invalid operation"
    elif tool in CUSTOM:
        if len(args)!=1 or not isinstance(args[0],str) or not 0<len(args[0].encode())<=1024:
            return "Invalid text"
    else:
        name = args[0]
        if name not in ("notes.txt","report.txt") or (tool == "write_file" and name != "report.txt"):
            return "Invalid file name"
        folder = ROOT / "demo_files"
        path = folder / name
        if folder.resolve() != folder or path.resolve() != path or path.is_symlink():
            return "Invalid path"
        if tool == "write_file" and (not isinstance(args[1],str) or not 0 < len(args[1].encode()) <= 1024):
            return "Invalid content"
    return "Checks passed"

def execute(tool,*args):
    stamp = datetime.now(timezone.utc).isoformat(timespec="milliseconds")
    start = time.perf_counter_ns()
    reason = check(tool,args)
    elapsed = round((time.perf_counter_ns()-start)/1000,2)
    allowed = reason == "Checks passed"
    outcome="Completed" if allowed else "Blocked"
    output = "Not executed"
    if allowed:
        try:
            if tool == "calculator":
                a,b,op = args
                output = str(OPS[op](a,b))
            elif tool in CUSTOM:
                output = KINDS[CUSTOM[tool]](args[0])
            else:
                path = ROOT / "demo_files" / args[0]
                if tool == "read_file":
                    with path.open(encoding="utf8") as f:
                        output = f.read(1024)
                else:
                    with path.open("x",encoding="utf8") as f:
                        f.write(args[1])
                    output = "Report created"
        except FileExistsError:
            outcome="Already exists"
            output = "File already exists. No changes made."
        except (OSError,UnicodeError):
            outcome="Unavailable"
            output = "File unavailable"
    row = dict(utc=stamp,session=SESSION,user_id=ACTOR,tool=tool,decision="ALLOW" if allowed else "DENY",
               reason=reason,check_us=elapsed)
    row["outcome"]=outcome
    row["request_id"]=append(row)
    return dict(row,output=output)
