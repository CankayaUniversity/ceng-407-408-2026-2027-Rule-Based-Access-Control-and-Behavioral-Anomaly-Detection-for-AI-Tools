import re,json,tempfile,os
from pathlib import Path

PATH=Path(__file__).resolve().with_name("tools.json")
BUILTINS={"read_file":"Read notes.txt or report.txt","write_file":"Create report.txt once","calculator":"Finite inputs up to ±1,000,000"}
KINDS={"Word count":lambda text:str(len(text.split())),
       "Character count":lambda text:str(len(text)),
       "Uppercase":lambda text:text.upper()}
def valid(name):
    return isinstance(name,str) and re.fullmatch('[a-z][a-z0-9_]{1,31}',name) and name not in BUILTINS
def load():
    if not PATH.exists():return {}
    data=json.loads(PATH.read_text(encoding='utf-8-sig'))
    if not isinstance(data,dict) or not all(valid(n) and k in KINDS for n,k in data.items()):
        raise ValueError('Invalid tool registry')
    return data
CUSTOM=load()
TOOLS=[*BUILTINS,*CUSTOM]

def register(account,name,kind):
    if account.role!='Admin':raise PermissionError
    registered=load()
    if not valid(name) or kind not in KINDS:raise ValueError('Use 2–32 lowercase letters, digits or underscores. Start with a letter.')
    if name in registered:raise ValueError('This name is already in use.')
    registered[name]=kind
    with tempfile.NamedTemporaryFile('w',dir=PATH.parent,delete=False) as f:
        json.dump(registered,f,indent=2)
    os.replace(f.name,PATH)
    CUSTOM.update(registered)
    TOOLS[:]=[*BUILTINS,*registered]
