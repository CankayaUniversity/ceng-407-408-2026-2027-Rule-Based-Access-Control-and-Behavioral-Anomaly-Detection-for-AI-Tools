import sys
from PySide6.QtCore import Qt,QTimer,Signal,QThread,QRectF
from PySide6.QtGui import QColor,QPainter,QPen,QFont,QRadialGradient
from PySide6.QtWidgets import (QApplication,QWidget,QFrame,QLabel,QLineEdit,QComboBox,
    QPushButton,QVBoxLayout,QHBoxLayout,QTableWidget,QTableWidgetItem,QHeaderView,
    QAbstractItemView,QMessageBox,QStackedWidget)
from access import ACCOUNTS,ROLES,Access,setup
from engine import TOOLS,rules
from client import Session

violet="#ae96ff"
red="#ff827f"
green="#70eab3"
muted="#99a6c3"
style="""
QWidget{background:#090e20;color:#f2f4ff;font:15px 'Segoe UI'}
QFrame#panel{background:#111830;border:1px solid #344268;border-radius:14px}
QLabel{background:transparent}
QPushButton,QLineEdit,QComboBox{padding:10px 14px;border-radius:8px;border:1px solid #394567;background:#151d37}
QPushButton:hover,QLineEdit:focus,QComboBox:focus{border-color:#a891ff;background:#222a4a}
QPushButton#accent{background:#704cda;border:1px solid #997cff;font-weight:600}
QPushButton#accent:hover{background:#815dec}
QPushButton#nav{background:transparent;border:none;text-align:left;padding:14px}
QPushButton#nav:checked{background:#392f73;color:white}
QPushButton#nav:hover{background:#292b54}
QTableWidget{background:#10162b;border:none;outline:none;selection-background-color:#302958}
QHeaderView::section{background:#1a2240;color:#bfc8e6;border:none;padding:9px}
QTableWidget::item{padding:6px;border-bottom:1px solid #273251}
QComboBox QAbstractItemView{selection-background-color:#392f73}
"""
def label(text,size=15,color="#f2f4ff",bold=False):
    w=QLabel(text)
    w.setTextFormat(Qt.PlainText)
    w.setStyleSheet(f"font-size:{size}px;color:{color};font-weight:{650 if bold else 400}")
    return w

def button(text,callback,kind="accent"):
    w=QPushButton(text)
    w.setObjectName(kind)
    w.setCursor(Qt.PointingHandCursor)
    w.clicked.connect(callback)
    return w

def combo(items):
    w=QComboBox()
    w.addItems(list(items))
    return w

def box(panel=False,horizontal=False):
    w=QFrame()
    if panel: w.setObjectName("panel")
    layout=(QHBoxLayout if horizontal else QVBoxLayout)(w)
    layout.setSpacing(12)
    m=18 if panel else 0
    layout.setContentsMargins(m,m,m,m)
    w.add=layout.addWidget
    w.space=layout.addStretch
    return w

def table(headers):
    t=QTableWidget(0,len(headers))
    t.setHorizontalHeaderLabels(headers)
    t.horizontalHeader().setSectionResizeMode(QHeaderView.Stretch)
    t.verticalHeader().hide()
    t.verticalHeader().setDefaultSectionSize(38)
    t.setShowGrid(False)
    t.setEditTriggers(QAbstractItemView.NoEditTriggers)
    t.setSelectionBehavior(QAbstractItemView.SelectRows)
    return t

def fill(t,rows):
    t.setRowCount(len(rows))
    for i,row in enumerate(rows):
        for j,text in enumerate(row):
            item=QTableWidgetItem(text)
            item.setTextAlignment(Qt.AlignCenter)
            item.setForeground(QColor({"ALLOW":green,"DENY":red}.get(text,"#dde3fa")))
            t.setItem(i,j,item)

class Trace(QWidget):
    def __init__(self):
        super().__init__()
        self.setMinimumHeight(138)
        self.timer=QTimer(self)
        self.timer.timeout.connect(self.step)
        self.index=self.end=-1
        self.success=False

    def show_result(self,r):
        self.success=r["decision"]=="ALLOW"
        self.end=4 if self.success else (2 if r["reason"]=="Not on allowlist" else 3)
        self.index=0
        self.timer.start(145)
        self.update()

    def step(self):
        self.index+=1
        if self.index>=self.end: self.timer.stop()
        self.update()

    def paintEvent(self,event):
        p=QPainter(self)
        p.setRenderHint(QPainter.Antialiasing)
        w=self.width()/5
        y=self.height()/2-13
        p.setPen(QColor("#303956"))
        for x in range(0,self.width(),19):
            for z in range(6,self.height(),19): p.drawPoint(x,z)
        for i,title in enumerate(["MCP Client","MCP Server","Allowlist","Parameters","Execution"]):
            x=w*(i+.5)
            c=("#586888" if i>self.index else violet if i<2 else
                red if i==self.end and not self.success else green)
            if i:
                p.setPen(QPen(QColor(violet if i<=self.index else "#485573"),2,
                              Qt.SolidLine if i<=self.index else Qt.DashLine))
                p.drawLine(int(x-w+31),int(y),int(x-31),int(y))
            grad=QRadialGradient(x,y,48)
            grad.setColorAt(0,QColor(c))
            grad.setColorAt(1,QColor("transparent"))
            p.setPen(Qt.NoPen)
            p.setBrush(grad)
            p.drawEllipse(QRectF(x-48,y-48,96,96))
            p.setBrush(QColor("#10162e"))
            p.setPen(QPen(QColor(c),2))
            p.drawEllipse(QRectF(x-31,y-31,62,62))
            p.setFont(QFont("Segoe UI Symbol",19))
            p.drawText(QRectF(x-30,y-30,60,60),Qt.AlignCenter,"×" if c==red else ["⇄","▤","✓","☷","▷"][i])
            p.setFont(QFont("Segoe UI",10,QFont.DemiBold))
            p.setPen(QColor("#dee4ff" if i<=self.index else muted))
            p.drawText(QRectF(x-w/2,y+37,w,28),Qt.AlignCenter,title)
        p.end()

class Call(QThread):
    result=Signal(dict)
    def run(self):
        try: self.result.emit(self.session.send(*self.payload))
        except Exception: self.result.emit({})

class Window(QStackedWidget):
    def __init__(self):
        super().__init__()
        self.setWindowTitle("Demo")
        self.resize(1120,730)
        self.worker=self.session=self.account=None
        self.login()

    def replace(self,w):
        old=self.currentWidget()
        self.addWidget(w)
        self.setCurrentWidget(w)
        if old:
            self.removeWidget(old)
            old.deleteLater()

    def login(self):
        if self.session: self.session.close()
        self.session=self.account=None
        self.first=not ACCOUNTS.exists()
        page=box()
        outer=box(horizontal=True)
        card=box(True)
        card.setFixedWidth(435)
        page.space()
        page.add(outer)
        page.space()
        outer.space()
        outer.add(card)
        outer.space()
        card.add(label("◈   DEMO",18,violet,True))
        card.add(label("Set up local access" if self.first else "Sign in",29,bold=True))
        self.role=combo(ROLES)
        self.password=QLineEdit()
        self.second=QLineEdit()
        for field in [self.password,self.second]: field.setEchoMode(QLineEdit.Password)
        if self.first:
            card.add(label("Choose two different passwords, 10+ characters.",14,muted))
            card.add(label("Admin password"))
        else:
            card.add(label("Local account",14,muted))
            card.add(self.role)
            card.add(label("Password",14,muted))
        card.add(self.password)
        if self.first:
            card.add(label("User password"))
            card.add(self.second)
        self.message=label("",14,red)
        card.add(self.message)
        card.add(button("Create accounts" if self.first else "Sign in   →",self.authenticate))
        (self.second if self.first else self.password).returnPressed.connect(self.authenticate)
        self.replace(page)
        self.password.setFocus()

    def authenticate(self):
        try:
            if self.first:
                setup(self.password.text(),self.second.text())
                self.login()
                return
            self.account=Access(self.role.currentText(),self.password.text())
        except PermissionError:
            self.message.setText("Sign-in failed. Check your account and password.")
            self.password.clear()
            return
        except (ValueError,OSError,KeyError):
            self.message.setText("Check password requirements and local account file.")
            return
        self.password.clear()
        self.workspace()

    def workspace(self):
        page=box(horizontal=True)
        page.layout().setContentsMargins(15,15,15,15)
        side=box(True)
        side.setFixedWidth(226)
        side.add(label("◈  Demo",21,violet,True))
        side.add(label("LOCAL   /   "+self.account.role.upper(),13,muted))
        self.pages=QStackedWidget()
        body=box()
        page.add(side)
        page.add(body,1)
        header=box(horizontal=True)
        self.title=label("",27,bold=True)
        header.add(self.title)
        header.space()
        header.add(button("＋  New request",lambda:self.goto(1)))
        body.add(header)
        body.add(self.pages,1)
        body.add(label("Local MCP    /    stdio                                      Default policy    DENY",14,muted))
        self.buttons=[]
        self.admin=self.account.role=="Admin"
        items=[("Live Monitor",self.monitor),("Request Console",self.console)]
        if self.admin: items.append(("Access Policies",self.policies))
        items.extend([("Activity Logs",self.logs),("Behavior Analysis",self.analysis)])
        for i,(title,build) in enumerate(items):
            b=button(title,lambda checked=False,n=i:self.goto(n),"nav")
            b.setCheckable(True)
            side.add(b)
            self.buttons.append(b)
            self.pages.addWidget(build())
        side.space()
        side.add(self.rf_status)
        side.add(self.data_status)
        self.logout=button("Sign out",self.login,"flat")
        side.add(self.logout)
        self.replace(page)
        self.goto(0)

    def goto(self,n):
        for i,b in enumerate(self.buttons): b.setChecked(i==n)
        title=self.buttons[n].text()
        self.title.setText(title)
        self.pages.setCurrentIndex(n)
        if title=="Activity Logs":
            fill(self.history,[self.format_row(r)+[r["session"],r["reason"]] for r in reversed(self.account.logs())])
        if title=="Access Policies": self.refresh_rules()

    def monitor(self):
        page=box()
        upper=box(True)
        self.trace=Trace()
        self.summary=label("Request trace   /   Ready",19,bold=True)
        self.detail=label("Send a request to inspect its path.",15,muted)
        self.detail.setWordWrap(True)
        self.detail.setMaximumHeight(68)
        upper.add(self.summary)
        upper.add(self.trace,1)
        upper.add(self.detail)
        page.add(upper,1)
        lower=box(True)
        self.activity=label("Session activity",19,bold=True)
        lower.add(self.activity)
        self.recent=table(["Time · UTC","Tool","Decision","Rule check"])
        lower.add(self.recent)
        page.add(lower,1)
        return page

    def console(self):
        page=box(True)
        page.add(label("MCP Client   /   New request",20,violet,True))
        self.tool=combo(TOOLS)
        page.add(self.tool)
        self.fields=QStackedWidget()
        read=box()
        self.filename=QLineEdit("notes.txt")
        read.add(label("File name    ·    notes.txt or report.txt",15,muted))
        read.add(self.filename)
        read.space()
        write=box()
        write.add(label("Create report.txt once    ·    demo text only, up to 1 KB",15,muted))
        self.content=QLineEdit("Sample report")
        write.add(self.content)
        write.space()
        calc=box()
        calc.add(label("First number    /    Operation    /    Second number",15,muted))
        row=box(horizontal=True)
        self.a,self.op,self.b=QLineEdit("5"),combo(["+","-","*","/"]),QLineEdit("2")
        for widget in (self.a,self.op,self.b): row.add(widget)
        calc.add(row)
        calc.space()
        for f in (read,write,calc): self.fields.addWidget(f)
        self.tool.currentIndexChanged.connect(self.fields.setCurrentIndex)
        page.add(self.fields)
        self.send=button("Send request    →",self.dispatch)
        page.add(self.send)
        self.status=label("",14,muted)
        page.add(self.status)
        page.space()
        return page

    def dispatch(self):
        if self.worker and self.worker.isRunning(): return
        if not self.session or not self.session.worker.is_alive(): self.session=Session()
        name=self.tool.currentText()
        if name=="calculator":
            try:
                args=dict(a=float(self.a.text()),b=float(self.b.text()),op=self.op.currentText())
                import math
                if not all(math.isfinite(args[k]) for k in ("a","b")): raise ValueError
            except ValueError:
                self.status.setText("Enter two finite numbers.")
                return
        elif name=="read_file": args=dict(filename=self.filename.text())
        else: args=dict(filename="report.txt",content=self.content.text())
        self.logout.setEnabled(False)
        self.send.setEnabled(False)
        self.status.setText("Waiting for the local MCP server…")
        self.worker=Call(self)
        self.worker.payload=(name,args)
        self.worker.session=self.session
        self.worker.result.connect(self.received)
        self.worker.start()

    def format_row(self,r):
        return [r["utc"][11:19],r["tool"],r["decision"],f"{float(r['check_us'])/1000:.3f} ms"]

    def received(self,r):
        self.logout.setEnabled(True)
        self.send.setEnabled(True)
        self.status.setText("")
        if not r:
            self.status.setText("No server response. Check logs before retrying.")
            self.goto(1)
            return
        self.account.rows.append({k:v for k,v in r.items() if k!="output"})
        self.update_prediction(r)
        self.summary.setText("Request trace    /    "+r["tool"]+"     ·     "+r["decision"])
        color=green if r["decision"]=="ALLOW" else red
        self.detail.setStyleSheet("color:"+color+";font-size:16px")
        self.detail.setText(r["reason"]+"    ·    "+r["output"][:160])
        self.detail.setToolTip(r["output"])
        self.activity.setText("Session activity    /    "+r["session"])
        fill(self.recent,[self.format_row(x) for x in reversed(self.account.rows) if x["session"]==r["session"]])
        self.goto(0)
        self.trace.show_result(r)

    def policies(self):
        page=box(True)
        page.add(label("Allowlist   /   policy.json",20,violet,True))
        self.policy_table=table(["Tool","Permission","Parameter constraint"])
        page.add(self.policy_table)
        self.target=combo(TOOLS)
        self.permission=combo(["DENY","ALLOW","REMOVE"])
        page.add(self.target)
        page.add(self.permission)
        page.add(button("Apply rule",self.apply_rule))
        self.notice=label("Unlisted tools are denied.",14,muted)
        page.add(self.notice)
        return page

    def refresh_rules(self):
        data=rules()
        fill(self.policy_table,[[k,data.get(k,"Default DENY"),v] for k,v in zip(TOOLS,["Two demo files","New report.txt only","±1,000,000 · no ÷ 0"])])

    def apply_rule(self):
        try:
            self.account.update(self.target.currentText(),self.permission.currentText())
            self.refresh_rules()
            self.notice.setText("Saved. Changes apply to the next request.")
        except OSError:
            self.notice.setText("Rule could not be saved.")

    def logs(self):
        page=box(True)
        page.add(label("All local sessions" if self.admin else "This sign-in only",16,violet))
        self.history=table(["UTC","Tool","Decision","Check","Session","Reason"])
        self.history.horizontalHeader().setSectionResizeMode(5,QHeaderView.ResizeToContents)
        page.add(self.history)
        return page

    def analysis(self):
        from pathlib import Path
        import json
        base=Path.home()/'Desktop/mcp_project'
        source=base/'processed/60s/unscaled/test.csv'
        page=box(True)
        self.model=None
        self.rf_status=label("Random Forest\nNot connected",14,red,True)
        self.data_status=label("Test data unavailable",13,muted)
        try:
            import pandas as pd
            data=pd.read_csv(source)
            sample=data.groupby('behavior_label').sample(n=5,random_state=407)
            self.data_status.setText(f"test.csv  /  {len(data):,} rows")
            self.data_status.setToolTip(str(source))
        except Exception as exc:
            sample=None
            page.add(label("Cannot read test sample. Check test.csv.",14,red))
            self.data_status.setToolTip(str(exc))
        try:
            import joblib, pandas as pd
            cfg=json.loads((base/'models/model_config.json').read_text())
            self.cols=cfg['features']
            model=joblib.load(base/'models'/cfg['model_file'])
            probe=pd.DataFrame([dict(request_rate=1/60,active_ratio=1/60,request_intensity=1.)])
            model.predict(probe[self.cols])
            self.model=model
            self.rf_status.setText("Random Forest\nConnected")
            self.rf_status.setStyleSheet("color:"+green+";font-weight:600")
            self.rf_status.setToolTip(str(base/'models'/cfg['model_file']))
            page.add(label("Random Forest    /    Connected",21,green,True))
        except Exception as exc:
            self.rf_status.setToolTip(str(exc))
            page.add(label("Random Forest unavailable. Check the model and dependencies.",15,red))
        if self.model is not None and sample is not None:
            try:
                hits=sum(self.model.predict(sample[self.cols])==sample.behavior_label)
                page.add(label(f"test.csv   /   {len(data):,} rows loaded   /   60s windows",15,muted))
                page.add(label(f"Test sample    /    {hits} of 10 correct  (5 normal, 5 anomalous)",16,violet))
            except Exception:
                page.add(label("Test sample prediction failed.",14,red))
        self.pred=label("Run a tool to see the current session prediction.",17)
        page.add(self.pred)
        page.add(label("Partial 60-second window (UTC). Server rules control permissions.",14,muted))
        page.space()
        return page

    def update_prediction(self,r):
        if self.model is None: return
        import pandas as pd
        seconds=[x['utc'][:19] for x in self.account.rows if x['session']==r['session'] and x['utc'][:16]==r['utc'][:16]]
        n,k=len(seconds),len(set(seconds))
        row=dict(request_rate=n/60,active_ratio=k/60,request_intensity=n/k)
        flag=self.model.predict(pd.DataFrame([row])[self.cols])[0]
        self.pred.setText(f"{r['utc'][11:16]} UTC   /   {n} calls   /   {k} active seconds   /   "+("Anomalous" if flag else "Normal"))

    def closeEvent(self,event):
        if self.worker and self.worker.isRunning():
            event.ignore()
            return
        if self.session: self.session.close()
        event.accept()

if __name__=="__main__":
    app=QApplication(sys.argv)
    app.setStyle("Fusion")
    app.setStyleSheet(style)
    win=Window()
    win.show()
    sys.exit(app.exec())
