import hashlib, hmac, secrets, json, csv, os, tempfile
from engine import ROOT, POLICY, TOOLS, rules

ACCOUNTS = ROOT / "local_accounts.json"
ROLES = ("User","Admin")

def derive(password,salt):
    return hashlib.scrypt(password.encode(),salt=bytes.fromhex(salt),n=32768,r=8,p=3,maxmem=67108864).hex()

def setup(admin,user):
    if min(len(user.strip()),len(admin.strip()))<10 or admin==user:
        raise ValueError
    values={}
    for role,password in zip(ROLES,(user,admin)):
        salt=secrets.token_hex(16)
        values[role]=[salt,derive(password,salt)]
    with ACCOUNTS.open("x",encoding="utf8") as f:
        json.dump(values,f)

class Access:
    def __init__(self,role,password):
        salt,expected=json.loads(ACCOUNTS.read_text(encoding="utf8"))[role]
        if not hmac.compare_digest(derive(password,salt),expected):
            raise PermissionError
        self.role=role
        self.user_id={"Admin":"ADM-001","User":"USR-001"}[role]
        self.rows=[]

    def logs(self):
        if self.role!="Admin":
            return self.rows.copy()
        from ledger import history
        return history()

    def update(self,tool,action):
        self.apply_changes({tool:action})

    def apply_changes(self,changes,expected=None):
        from catalog import load,CUSTOM
        if self.role!="Admin":
            raise PermissionError("Administrator access required.")
        if load()!=CUSTOM:
            raise ValueError("Tools changed in another window. Restart the demo.")
        validate_changes(changes)
        data=read_policy(POLICY)
        if expected is not None and data!=expected:
            raise ValueError("Permissions changed. Clear the preview and reload.")
        for tool,action in changes.items():
            if action=="REMOVE":
                data.pop(tool,None)
            else:
                data[tool]=action
        atomic_json(POLICY,data)

    def delete_tool(self,name):
        from catalog import CUSTOM,load,PATH
        if self.role!="Admin" or name not in CUSTOM:
            raise PermissionError("Only custom tools can be deleted by an administrator.")
        registered=load()
        if registered!=CUSTOM:
            raise ValueError("Tools changed in another window. Restart the demo.")
        original=read_policy(POLICY)
        self.apply_changes({name:"REMOVE"},original)
        del registered[name]
        try:
            atomic_json(PATH,registered)
        except OSError:
            atomic_json(POLICY,original)
            raise
        del CUSTOM[name]
        TOOLS.remove(name)


def atomic_json(path,data):
    with tempfile.NamedTemporaryFile("w",dir=path.parent,delete=False) as f:
        json.dump(data,f,indent=2)
    try:
        os.replace(f.name,path)
    finally:
        if os.path.exists(f.name):
            os.unlink(f.name)


def validate_changes(data,importing=True):
    if not isinstance(data,dict) or (importing and not data):
        raise ValueError("Expected a JSON object with tool names and permissions.")
    for name,action in data.items():
        if name not in TOOLS:
            raise ValueError(f"Unknown tool: {name[:40]}")
        if action not in (("ALLOW","DENY","REMOVE") if importing else ("ALLOW","DENY")):
            raise ValueError(f"Invalid permission for {name}.")


def read_policy(path,importing=False):
    def unique(pairs):
        data=dict(pairs)
        if len(data)!=len(pairs):
            raise ValueError("Duplicate tool names are not allowed.")
        return data
    with path.open("rb") as f:
        raw=f.read(262145)
    if len(raw)>262144:
        raise ValueError("File exceeds 256 KB.")
    try:
        data=json.loads(raw.decode("utf-8-sig"),object_pairs_hook=unique)
    except (UnicodeError,json.JSONDecodeError,RecursionError):
        raise ValueError("Invalid JSON. Use a UTF-8 file with tool names and permissions.")
    validate_changes(data,importing)
    return data
