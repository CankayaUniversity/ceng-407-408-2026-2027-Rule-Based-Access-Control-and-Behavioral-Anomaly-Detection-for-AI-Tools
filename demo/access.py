import hashlib, hmac, secrets, json, csv, os, tempfile
from engine import ROOT, POLICY, LOG, TOOLS, rules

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
        self.rows=[]

    def logs(self):
        if self.role!="Admin":
            return self.rows.copy()
        if not LOG.exists():
            return []
        with LOG.open(encoding="utf8") as f:
            return list(csv.DictReader(f))

    def update(self,tool,action):
        if self.role!="Admin" or tool not in TOOLS or action not in ("ALLOW","DENY","REMOVE"):
            raise PermissionError
        data=rules()
        if action=="REMOVE":
            data.pop(tool,None)
        else:
            data[tool]=action
        with tempfile.NamedTemporaryFile("w",dir=ROOT,delete=False) as f:
            json.dump(data,f,indent=2)
        os.replace(f.name,POLICY)
