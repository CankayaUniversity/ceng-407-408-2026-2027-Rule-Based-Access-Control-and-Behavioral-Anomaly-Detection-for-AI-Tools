import appearance
import rules_panel
from picker import Picker,new_tool
from catalog import CUSTOM,BUILTINS,register
from controls import Choices,live_tip
import insights,request_log
import overview
from dashboard import BASE, CONFIG, SIZE, Ring, features, summarize
import sys
from PySide6.QtCore import Qt,QTimer,Signal,QThread,QRectF
from PySide6.QtGui import QColor,QPainter,QPen,QFont,QRadialGradient
from PySide6.QtWidgets import (QApplication,QWidget,QFrame,QLabel,QLineEdit,QComboBox,
    QPushButton,QVBoxLayout,QHBoxLayout,QTableWidget,QTableWidgetItem,QHeaderView,
    QAbstractItemView,QMessageBox,QStackedWidget)
from access import ACCOUNTS,ROLES,Access,setup
from engine import TOOLS,rules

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
style+="""
QFrame { background:transparent }
QFrame#panel {background:#121b31;border:1px solid #253350;border-radius:15px}
QStackedWidget {background:#090e20}
QPushButton#nav {padding:10px 7px;font-size:14px;color:#b9c5df}
QPushButton#nav:checked {background:#342b64;color:#f2edff;font-weight:600}
QPushButton#link {background:transparent;color:#bcaaff;border:none;padding:3px;font-size:14px}
QPushButton#flat,QComboBox {padding:7px 12px;font-size:14px}
QTableWidget {background:#121b31;font-size:14px}
QHeaderView::section {background:#1b2743;color:#b0bfda;font-size:13px;border:none;padding:7px}
QToolTip {background:#16213c;color:#edf2ff;border:1px solid #6555a6;border-radius:9px;padding:10px;font-size:13px}
"""
style+=request_log.SCROLL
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
    for column,title in enumerate(headers):
        if title in ("Decision","Access","Permission"):
            t.setItemDelegateForColumn(column,request_log.DecisionDelegate(t))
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
            base={"ALLOW":green,"DENY":red}.get(text,"#dde3fa")
            item.setData(Qt.UserRole+17,base)
            item.setForeground(QColor(appearance.color(base)))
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
        self.end=4 if self.success else (2 if r["reason"] in ("Not on allowlist","Explicit denial","Default denial") else 3)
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
        if not appearance.light:
            p.setPen(QColor("#303956"))
            for x in range(0,self.width(),19):
                for z in range(6,self.height(),19): p.drawPoint(x,z)
        for i,title in enumerate(["MCP Client","MCP Server","Allowlist","Parameters","Execution"]):
            x=w*(i+.5)
            c=("#586888" if i>self.index else violet if i<2 else
                red if i==self.end and not self.success else green)
            symbol="Denied" if c==red else ["Request Console","Dashboard","Access Policies","Activity Logs","Allowed"][i]
            c=appearance.color(c)
            if i:
                p.setPen(QPen(QColor(appearance.color(violet) if i<=self.index else "#73829c"),2,
                              Qt.SolidLine if i<=self.index else Qt.DashLine))
                p.drawLine(int(x-w+31),int(y),int(x-31),int(y))
            p.setBrush(QColor("#e5eaf2" if appearance.light else "#10162e"))
            p.setPen(QPen(QColor(c),2))
            p.drawEllipse(QRectF(x-29,y-29,58,58))
            overview.icon(symbol,c).paint(p,QRectF(x-19,y-19,38,38).toRect())
            font=QFont("Segoe UI")
            font.setPixelSize(15)
            font.setWeight(QFont.DemiBold)
            p.setFont(font)
            p.setPen(QColor(appearance.color("#dee4ff" if i<=self.index else muted)))
            p.drawText(QRectF(x-w/2,y+37,w,28),Qt.AlignCenter,title)
        p.end()

class Call(QThread):
    result=Signal(dict)
    def run(self):
        try: self.result.emit(self.session.send(*self.payload))
        except Exception: self.result.emit({})

class ModelLoader(QThread):
    result=None
    error=""
    def run(self):
        import json
        base=BASE
        source=base/'test.csv'
        try:
            import pandas as pd
            from build_exp9 import COLS,DATASET,digest
            cfg=json.loads((base/'model_config.json').read_text())
            if cfg['dataset']!=DATASET or cfg['experiment']!='Exp 9' or cfg['features']!=COLS:
                raise ValueError('Unexpected model configuration')
            for name in ('test.csv','exp9.joblib'):
                if digest(base/name)!=cfg['files'][name]: raise ValueError('Model asset mismatch')
            data=pd.read_csv(source,index_col='source_row')
            if len(data)!=335 or list(data.columns)!=COLS+['behavior_label']: raise ValueError('Unexpected test data')
            if set(data.behavior_label.unique())!={0,1}: raise ValueError("Expected binary labels")
            sample=data.groupby('behavior_label').sample(n=SIZE,random_state=CONFIG['seed'])
            import joblib
            model=joblib.load(base/'exp9.joblib')
            if list(model.feature_names_in_)!=COLS or model.n_estimators!=200 or list(model.classes_)!=[0,1]:
                raise ValueError('Expected four-input classifier')
            inputs=sample[COLS]
            self.result=(model,COLS,DATASET,sample,model.predict(inputs),model.predict_proba(inputs)[:,1])
        except Exception as exc:
            self.error=str(exc)

class Window(QStackedWidget):
    def __init__(self):
        super().__init__()
        self.setWindowTitle("Demo")
        self.base_style=style
        self.resize(1160,810)
        self.loader=None
        QApplication.instance().aboutToQuit.connect(self.wait_loader)
        self.worker=self.session=self.account=None
        self.login()

    def wait_loader(self):
        if self.loader:self.loader.wait()

    def showEvent(self,event):
        super().showEvent(event)
        appearance.caption(self)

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
        appearance.install(self)
        appearance.theme(self,'Dark')
        if self.isFullScreen():self.showNormal()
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
        card.layout().setContentsMargins(30,26,30,28)
        header=box()
        header.layout().setSpacing(5)
        mark=QLabel()
        mark.setPixmap(overview.brand_icon().pixmap(72,72))
        mark.setAccessibleName("Demo shield")
        brand=label("Demo",28,"#f2f4ff",True)
        subtitle=label("Set up local access" if self.first else "Sign in to your local account",15,muted)
        for part in (mark,brand,subtitle):
            part.setAlignment(Qt.AlignCenter)
            header.add(part)
        card.add(header)
        card.layout().addSpacing(8)
        self.role=Choices(ROLES)
        self.password=QLineEdit()
        self.second=QLineEdit()
        for field in [self.password,self.second]: field.setEchoMode(QLineEdit.Password)
        if self.first:
            card.add(label("Choose two different passwords, 10+ characters.",14,muted))
            card.add(label("Admin password"))
        else:
            card.add(label("Account type",14,muted))
            card.add(self.role)
            card.add(label("Password",14,muted))
        card.add(self.password)
        if self.first:
            card.add(label("User password"))
            card.add(self.second)
        self.message=label("",14,red)
        self.message.hide()
        self.message.setWordWrap(True)
        card.add(self.message)
        card.layout().addSpacing(6)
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
            self.message.show()
            self.message.setText("Sign-in failed. Check your account and password.")
            self.password.clear()
            return
        except (ValueError,OSError,KeyError):
            self.message.show()
            self.message.setText("Check password requirements and local account file.")
            return
        self.password.clear()
        appearance.read(self)
        self.workspace()

    def workspace(self):
        page=box(horizontal=True)
        page.layout().setContentsMargins(15,15,15,15)
        side=box(True)
        side.setFixedWidth(212)
        brand_row=box(horizontal=True)
        logo=QLabel()
        logo.setPixmap(overview.brand_icon().pixmap(32,32))
        brand_row.add(logo)
        brand_row.add(label("Demo",21,violet,True),1)
        side.add(brand_row)
        side.add(label("LOCAL   /   "+self.account.role.upper(),13,muted))
        self.pages=QStackedWidget()
        body=box()
        page.add(side)
        page.add(body,1)
        header=box(horizontal=True)
        self.title=label("",27,bold=True)
        header.add(self.title,1)

        self.new_request=button("+  New request",lambda:self.goto(2 if self.admin else 1))
        self.help_button=button("Help  ·  F1",lambda:insights.help_dialog(self,label,button),"flat")

        self.help_button.setToolTip("Open guidance for this page")
        header.add(self.help_button)
        header.add(self.new_request)
        body.add(header)
        body.add(self.pages,1)
        self.feedback=label("",13,muted)
        self.feedback.hide()
        self.feedback_timer=QTimer(self.feedback)
        self.feedback_timer.setSingleShot(True)
        self.feedback_timer.timeout.connect(self.feedback.hide)
        self.feedback.setWordWrap(True)
        self.feedback.setAccessibleName("Action result")
        body.add(self.feedback)
        self.buttons=[]
        self.admin=self.account.role=="Admin"
        items=[("Live Monitor",self.monitor),("Request Console",self.console)]
        if self.admin:
            items.insert(0,("Dashboard",self.dashboard))
            items.append(("Access Policies",self.policies))
        items.append(("Activity Logs",self.logs))
        self.scored_calls=[]
        self.model=None
        if self.admin: items.append(("Behavior Analysis",self.analysis))
        items.append(("Settings",lambda:appearance.build(self,box,label,button)))
        for i,(title,build) in enumerate(items):
            b=button(title,lambda checked=False,n=i:self.goto(n),"nav")
            b.setIcon(overview.icon(title))
            b.setIconSize(overview.QSize(24,24))
            b.setCheckable(True)
            side.add(b)
            self.buttons.append(b)
            self.pages.addWidget(build())
        side.space()
        self.profile_name=label("",15,bold=True)
        self.profile_name.setMaximumWidth(172)
        side.add(self.profile_name)
        side.add(label(self.account.user_id,14,violet,True))
        if self.admin:
            side.add(self.rf_status)
            side.add(self.data_status)
        self.logout=button("Sign out",self.login,"flat")
        side.add(self.logout)
        self.replace(page)
        self.goto(0)
        appearance.install(self)
        appearance.theme(self,self.prefs['theme'])
        appearance.screen(self,self.prefs['mode'])

    def notify(self,title,message,tone="info"):
        bg,fg={"success":("#153c3d","#70eab3"),"error":("#4b2539","#ff8397"),
               "info":("#342b64","#bcaaff")}[tone]
        self.feedback.setStyleSheet(f"background:{bg};color:{fg};padding:9px 14px;border-radius:8px;font-size:14px;font-weight:600")
        appearance.restyle(self.feedback)
        self.feedback.setText(title+"   /   "+" ".join(message.split())[:165])
        self.feedback.setToolTip(message)
        self.feedback.show()
        self.feedback_timer.start(6500 if tone=="error" else 4000)

    def goto(self,n):
        for i,b in enumerate(self.buttons): b.setChecked(i==n)
        title=self.buttons[n].text()
        self.title.setText(title)
        self.title.updateGeometry()
        self.new_request.setVisible(title!="Request Console")
        self.pages.setCurrentIndex(n)
        if title=="Dashboard": self.refresh_dashboard()
        if title=="Behavior Analysis":insights.refresh_sessions(self)
        if title=="Activity Logs":
            self.load_log()
        if title=="Access Policies": self.refresh_rules()

    def dashboard(self):
        return overview.build(self,box,label,button,table)

    def refresh_dashboard(self):
        fill(self.latest,overview.refresh(self))

    def monitor(self):
        page=box()
        upper=box(True)
        self.trace=Trace()
        self.summary=label("Request trace   /   Ready",19,bold=True)
        self.detail=label("Start with + New request. Select a tool, check its inputs and press Send request.",15,muted)
        self.detail.setWordWrap(True)
        self.detail.setMaximumHeight(68)
        headline=box(horizontal=True)
        headline.add(self.summary)
        self.trace_badge=request_log.DecisionBadge()
        headline.add(self.trace_badge)
        headline.space()
        upper.add(headline)
        upper.add(self.trace,1)
        upper.add(self.detail)
        page.add(upper,1)
        lower=request_log.logs(self,box,button,label,table,fill,live=True)
        self.recent=self.live_log.history
        page.add(lower,2)
        return page

    def console(self):
        from PySide6.QtWidgets import QTextBrowser
        import json,html,math
        page=box()
        page.setStyleSheet("""
        QStackedWidget{background:transparent}
        QPushButton#pick{background:#121b31;border:1px solid #2b3959;text-align:left;padding:14px;font-size:16px;font-weight:600;border-radius:13px}
        QPushButton#pick:hover{border-color:#8474cf;background:#192442}
        QPushButton#pick:checked{background:#28234e;border:1px solid #ad91ff;color:#e3d8ff}
        QTextBrowser{background:#0b1225;border:1px solid #253350;border-radius:9px;padding:9px}
        QPushButton#preset{background:#202c49;border:none;color:#c9d7f4;padding:6px 11px;font-size:13px}
        QPushButton#preset:hover{background:#3b3666}
        """)
        overview.paths.update({
            'read_file':'M5 2h9l5 5v15H5z M14 2v6h5 M9 12h6M9 16h5',
            'write_file':'M19 13v8H3V5h8 M9 15l1-4 9-9 3 3-9 9z',
            'calculator':'M5 2h14v20H5z M8 6h8v3H8z M9 13h.1 M15 13h.1 M9 17h.1 M15 17h.1',
            'send':'M3 3l19 9-19 9 4-9z M7 12h14'})
        page.add(label("Choose a tool",17,bold=True))
        self.tool=Picker(TOOLS)
        page.add(self.tool)
        main=box(horizontal=True)
        form=box(True)
        preview=box(True)
        main.add(form,11)
        main.add(preview,10)
        page.add(main,1)
        form.add(label("Parameters",19,bold=True))
        self.fields=QStackedWidget()
        self.fields.setFixedHeight(180)
        form.add(self.fields)
        def hint(msg):
            line=label(msg,14,muted)
            line.setWordWrap(True)
            return line
        read=box()
        read.add(hint("Read a text file from the local demo folder."))
        read.add(label("File name",14,bold=True))
        self.filename=QLineEdit("notes.txt")
        read.add(self.filename)
        presets=box(horizontal=True)
        for name in ('notes.txt','report.txt'):
            presets.add(button(name,lambda checked=False,n=name:self.filename.setText(n),'preset'))
        presets.space()
        read.add(presets)
        read.space()
        write=box()
        write.add(hint("Create report.txt in the demo folder. Existing files cannot be overwritten."))
        write.add(label("Report content",14,bold=True))
        self.content=QLineEdit("Sample report")
        write.add(self.content)
        counter=label("",13,muted)
        write.add(counter)
        write.space()
        calc=box()
        calc.add(hint("Enter two values and select an operation."))
        row=box(horizontal=True)
        self.a,self.op,self.b=QLineEdit("5"),Choices(["+","-","*","/"],["+",chr(8722),chr(215),chr(247)],["Add","Subtract","Multiply","Divide"]),QLineEdit("2")
        for key,widget in zip(["First value","Operator","Second value"],[self.a,self.op,self.b]):
            column=box()
            column.add(label(key,13,muted))
            column.add(widget)
            row.add(column,2 if widget is self.op else 1)
        self.a.setMinimumHeight(44)
        self.b.setMinimumHeight(44)
        calc.add(row)
        calc.add(hint("Values must be between −1,000,000 and 1,000,000."))
        calc.space()
        custom=box()
        self.text_hint=hint("")
        custom.add(self.text_hint)
        self.tool_text=QLineEdit("A short example")
        custom.add(self.tool_text)
        custom.space()
        for f in (read,write,calc,custom): self.fields.addWidget(f)
        self.status=hint("")
        form.add(self.status)
        actions=box(horizontal=True)
        def reset():
            i=self.tool.currentIndex()
            if i==0:self.filename.setText("notes.txt")
            elif i==1:self.content.setText("Sample report")
            elif i>=3:self.tool_text.setText("A short example")
            else:
                self.a.setText("5")
                self.b.setText("2")
                self.op.setCurrentIndex(0)
            self.status.clear()
        actions.add(button("Reset",reset,"flat"))
        actions.space()
        self.send=button("  Send request",self.dispatch)
        self.send.setIcon(overview.icon('send','#ffffff'))
        self.send.setIconSize(overview.QSize(22,22))
        actions.add(self.send)
        form.add(actions)
        form.space()
        heading=box(horizontal=True)
        heading.add(label("Request preview",18,bold=True))
        heading.space()
        heading.add(label("JSON",13,violet,True))
        preview.add(heading)
        code=QTextBrowser()
        self.preview=code
        code.setMinimumHeight(140)
        code.setMaximumHeight(270)
        preview.add(code,1)
        preview.add(hint("The server checks permissions and parameters before running the tool."))
        preview.space()
        def update():
            i=self.tool.currentIndex()
            self.fields.setCurrentIndex(min(i,3))
            if i>=3:self.text_hint.setText(CUSTOM[self.tool.currentText()]+"   /   Enter up to 1,024 bytes of text.")
            counter.setText(f"{len(self.content.text().encode())} / 1,024 bytes")
            try:
                payload=dict(name=self.tool.currentText(),arguments=self.request_args())
                raw=json.dumps(payload,indent=2,ensure_ascii=False)
            except ValueError:
                code.setPlainText("Enter two finite numbers to preview the request.")
                return
            lines=[]
            for line in raw.splitlines():
                key,sep,value=line.partition(': ')
                lines.append('<span style="color:#bfa6ff">'+html.escape(key)+'</span>'+sep+'<span style="color:#72e6c4">'+html.escape(value)+'</span>')
            code.setHtml(appearance.css('<pre style="white-space:pre-wrap;font-family:Consolas;font-size:14px">'+chr(10).join(lines)+'</pre>'))
        self.tool.currentIndexChanged.connect(update)
        self.tool.currentIndexChanged.connect(lambda *_:self.status.clear())
        for field in (self.a,self.b,self.content,self.filename,self.tool_text):field.textChanged.connect(update)
        self.op.currentTextChanged.connect(update)
        self.refresh_preview=update
        update()
        footer=box(True,horizontal=True)
        footer.add(label("Last request",14,muted,True))
        self.last_result=label("No requests in this session",14,muted)
        footer.add(self.last_result)
        self.result_badge=request_log.DecisionBadge()
        footer.add(self.result_badge)
        footer.space()
        footer.add(button("Live Monitor →",lambda:self.goto(1 if self.admin else 0),"link"))
        page.add(footer)
        return page

    def request_args(self):
        import math
        name=self.tool.currentText()
        if name in CUSTOM:return dict(text=self.tool_text.text())
        if name=="read_file": return dict(filename=self.filename.text())
        if name=="write_file": return dict(filename="report.txt",content=self.content.text())
        a,b=float(self.a.text()),float(self.b.text())
        if not all(map(math.isfinite,(a,b))): raise ValueError
        return dict(a=a,b=b,op=self.op.currentText())

    def dispatch(self):
        if self.worker and self.worker.isRunning(): return
        try:
            from client import Session
        except ImportError as exc:
            self.status.setText(f"MCP dependency unavailable: {exc}")
            return
        if not self.session or not self.session.worker.is_alive(): self.session=Session(self.account.user_id)
        name=self.tool.currentText()
        try:
            args=self.request_args()
        except ValueError:
            self.status.setText("Enter two finite numbers.")
            return
        self.logout.setEnabled(False)
        self.send.setEnabled(False)
        self.status.setText("Waiting for the local MCP server…")
        self.worker=Call(self)
        self.worker.payload=(name,args)
        self.worker.session=self.session
        self.worker.result.connect(self.received)
        self.notify("Request sent",name+"  /  Waiting for a response")
        self.worker.start()

    def format_row(self,r):
        return [r["utc"][11:19],r["tool"],r["decision"],f"{float(r['check_us'])/1000:.3f} ms"]

    def received(self,r):
        self.logout.setEnabled(True)
        self.send.setEnabled(True)
        self.status.setText("")
        if not r:
            self.notify("Request failed","No server response.","error")
            self.status.setText("No server response. Check logs before retrying.")
            self.goto(2 if self.admin else 1)
            return
        self.account.rows.append({k:v for k,v in r.items() if k!="output"})
        self.last_result.setText(f"{r['request_id']}   /   {r['tool']}   /   {r['utc'][11:19]} UTC")
        self.summary.setText(f"Request {r['request_id']}   /   {r['tool']}")
        self.trace_badge.display(r["decision"])
        self.result_badge.display(r["decision"])
        if self.admin:self.update_prediction(r,self.worker.payload[1])
        color=green if r["decision"]=="ALLOW" else red
        self.detail.setStyleSheet("color:"+color+";font-size:16px")
        appearance.restyle(self.detail)
        self.detail.setText(r["reason"]+"    ·    "+r["output"][:160])
        self.detail.setToolTip(r["output"])
        if appearance.light:appearance.restyle(self.currentWidget())
        self.live_log.load_log()
        self.goto(1 if self.admin else 0)
        self.trace.show_result(r)
        allowed=r["decision"]=="ALLOW"
        completed=allowed and r["outcome"]=="Completed"
        result=r["output"] if allowed else r["reason"]
        self.notify("Request allowed" if allowed else "Request denied",
                    f"{r['request_id']}  /  {r['tool']}  /  {result}",
                    "success" if completed else ("info" if allowed else "error"))

    def policies(self):
        page=box(True)
        top=box(horizontal=True)
        top.add(label("Tool permissions",19,bold=True))
        top.space()
        from picker import rule_editor
        self.preview_button=button("Pending rules",lambda:self.pending_panel.setVisible(self.pending_panel.isHidden()),"flat")
        top.add(self.preview_button)
        top.add(button("Manage rule",lambda:rule_editor(self,label,button),"flat"))
        top.add(button("+  Add tool",lambda:new_tool(self,label,button)))
        page.add(top)
        self.policy_table=table(["Tool","Permission","Operation / limits"])
        self.policy_table.horizontalHeader().setSectionResizeMode(2,QHeaderView.ResizeToContents)
        split=box(horizontal=True)
        left=box()
        left.add(self.policy_table,1)
        split.add(left,1)
        self.pending_panel=rules_panel.build(self,box,label,button)
        split.add(self.pending_panel)
        page.add(split,1)
        self.policy_table.horizontalHeaderItem(2).setToolTip("These input checks apply even when the tool is allowed. Select a row for details.")
        self.limit_note=label("",14,muted)
        self.limit_note.setWordWrap(True)
        self.limit_note.setMinimumHeight(62)
        left.add(self.limit_note)
        self.target=Picker(TOOLS)
        self.permission=Picker(["DENY","ALLOW","REMOVE"])
        row=box(horizontal=True)
        for title,selector in [("Tool",self.target),("Access rule",self.permission)]:
            panel=box()
            panel.add(label(title,14,muted))
            panel.add(selector)
            row.add(panel,1)
        left.add(row)
        self.rule_button=button("Apply rule",self.apply_rule)
        actions=box(horizontal=True)
        actions.add(self.rule_button,1)
        self.delete_button=button("Delete tool",lambda:rules_panel.confirm_delete(self,self.target.currentText(),label,button),"flat")
        self.delete_button.setStyleSheet("QPushButton{color:#ff8397;background:#4b2539;font-weight:600}")
        actions.add(self.delete_button)
        left.add(actions)
        self.notice=label("One rule per tool. REMOVE restores default denial.",14,muted)
        self.notice.setWordWrap(True)
        left.add(self.notice)
        self.policy_table.currentCellChanged.connect(lambda i,*_:self.target.setCurrentIndex(i) if i>=0 else None)
        self.target.currentTextChanged.connect(self.sync_rule)
        return page

    def sync_rule(self):
        name=self.target.currentText()
        self.delete_button.setVisible(name in CUSTOM)
        if self.policy_table.currentRow()!=self.target.currentIndex():self.policy_table.selectRow(self.target.currentIndex())
        self.limit_note.setText(name+"   /   "+self.limit_explanation(name))
        action=rules().get(name)
        self.permission.setCurrentText(action or "DENY")
        self.rule_button.setText("Update rule" if action else "+  Add rule")
        self.notice.setText("One rule per tool. REMOVE restores default denial.")

    def add_tool(self,name,kind):
        if self.worker and self.worker.isRunning():raise ValueError("Wait for the current request.")
        register(self.account,name,kind)
        if self.session:
            self.session.close()
            self.session=None
        for picker in (self.tool,self.target,self.log_filters[1],self.live_log.log_filters[1],self.call_filters[1]):
            for key in TOOLS:
                if picker.findText(key)<0:picker.addItem(key)
        self.target.setCurrentText(name)
        self.tool.setCurrentText(name)
        self.refresh_rules()
        self.notice.setText(f"{name} created. Default DENY. Select ALLOW and Add rule to enable it.")

    def delete_custom(self,name):
        if self.worker and self.worker.isRunning():
            raise ValueError("Wait for the current request to finish.")
        if self.pending_panel.pending:
            raise ValueError("Apply or clear pending rules before deleting a tool.")
        self.account.delete_tool(name)
        if self.session:
            self.session.close()
            self.session=None
        for selector in (self.target,self.tool,self.log_filters[1],self.live_log.log_filters[1],self.call_filters[1]):
            index=selector.findText(name)
            if index>=0:
                if selector.currentIndex()==index:selector.setCurrentIndex(0)
                selector.removeItem(index)
        self.refresh_rules()
        self.notify("Tool deleted",name+" and its rule were removed. Activity history was retained.","success")

    def limit_explanation(self,name):
        return {
            "read_file":"Only notes.txt and report.txt in the demo folder can be read. The tool returns up to 1,024 characters. A missing file returns no content.",
            "write_file":"Creates report.txt once. Enter 1 to 1,024 bytes of UTF-8 text. Existing files cannot be overwritten, even with ALLOW.",
            "calculator":"Each input must be a finite number between -1,000,000 and 1,000,000. Division by zero is blocked even with ALLOW."
        }.get(name, CUSTOM.get(name,"Text")+" accepts 1 to 1,024 bytes of UTF-8 text. It does not read or write files.")

    def refresh_rules(self):
        data=rules()
        fill(self.policy_table,[[k,data.get(k,"Default DENY"),BUILTINS.get(k) or CUSTOM[k]+" / 1 KB"] for k in TOOLS])
        for i,name in enumerate(TOOLS):
            self.policy_table.item(i,2).setToolTip(self.limit_explanation(name))
        self.sync_rule()

    def apply_rule(self):
        try:
            target=self.target.currentText()
            action=self.permission.currentText()
            existed=target in rules()
            self.account.update(target,action)
            self.notify("Rule removed" if action=="REMOVE" else ("Rule updated" if existed else "Rule added"),target+"  /  "+("Default DENY" if action=="REMOVE" else action),"success")
            self.refresh_rules()
            self.notice.setText(f"{target}   /   "+("Default DENY" if action=="REMOVE" else action)+"   /   Applies to the next request.")
        except (OSError,ValueError) as exc:
            self.notify("Update failed",str(exc),"error")
            self.notice.setText("Rule could not be saved.")

    def logs(self):
        return request_log.logs(self,box,button,label,table,fill)

    def analysis(self):
        page=self.analysis_page=box()
        self.pending_scores=[]
        self.rf_status=label("Random Forest\nLoading...",14,muted,True)
        self.data_status=label("Loading model...",13,muted)
        insights.render(self,page,None,box,button,label,table,fill)
        self.pred.setText("Loading model...")
        self.window_note.setText("You can send requests while the model loads.")
        if self.loader is None or (self.loader.isFinished() and self.loader.error):
            self.loader=ModelLoader()
            self.loader.finished.connect(self.model_ready)
            self.loader.start()
        elif self.loader.isFinished():
            self.model_ready()
        return page

    def model_ready(self):
        if not self.account or not self.admin or self.model is not None:return
        if self.loader.result is None:
            self.rf_status.setText("Random Forest\nUnavailable")
            self.data_status.setText("Check model files")
            self.rf_status.setToolTip(self.loader.error)
            self.pred.setText("Model unavailable")
            self.window_note.setText("Access checks still work. Check model files and dependencies.")
            self.pending_scores.clear()
        else:
            self.model,self.cols,dataset,sample,predictions,scores=self.loader.result
            self.rf_status.setText("Random Forest\nConnected")
            self.rf_status.setStyleSheet("color:"+green+";font-weight:600")
            self.rf_status.setToolTip(dataset+' / 200 trees')
            self.data_status.setText("335 test rows")
            self.pred.setText("Waiting for a request")
            self.window_note.setText("Send two requests to begin session scoring.")
            insights.render_sample(self,self.analysis_page,sample,predictions,scores,box,label,table,fill)
            for r,args in self.pending_scores:
                self.update_prediction(r,args)
            self.pending_scores.clear()
        if appearance.light:
            appearance.restyle(self.analysis_page)
            appearance.restyle(self.rf_status)
        if self.title.text()=="Behavior Analysis":insights.refresh_sessions(self)

    def update_prediction(self,r,args):
        if self.model is None:
            if not self.loader.error:
                self.pending_scores.append((r,{k:v for k,v in args.items() if k!="content"}))
            return
        import pandas as pd
        rows=[x for x in self.account.rows if x['session']==r['session']]
        for i,entry in enumerate(rows):
            if entry['request_id']==r['request_id']:
                rows=rows[:i+1]
                break
        n=len(rows)
        row=features(rows)
        if row is None:
            self.pred.setText('Waiting for a second call')
            self.live_score.setText('—')
            self.window_note.setText('One call recorded. Send another to measure the interval.')
            detail=live_tip(r,args,None,None,n,row)
            self.record_call(r,n,detail,'—','Pending')
            return
        frame=pd.DataFrame([row])[self.cols]
        try:
            flag=self.model.predict(frame)[0]
            prob=self.model.predict_proba(frame)[0,list(self.model.classes_).index(1)]
        except Exception:
            self.pred.setText("Score unavailable")
            self.live_score.setText("—")
            self.window_note.setText("Check the model configuration.")
            return
        self.pred.setText("Anomalous" if flag else "Normal")
        self.live_score.setText(f"{prob:.2%}")
        self.live_score.setStyleSheet("font-size:26px;font-weight:600;color:"+(overview.rose if flag else overview.mint))
        self.window_note.setText(f"{n} calls   /   {row[self.cols[0]]:.2f} s mean interval   /   {row[self.cols[3]]:.1%} unique")
        detail=live_tip(r,args,prob,flag,n,row)
        self.record_call(r,n,detail,f"{prob:.2%}","Anomalous" if flag else "Normal")

    def record_call(self,r,n,detail,score,prediction):
        for widget in (self.live_score,self.pred,self.window_note,self.live_card):
            widget.setToolTip(detail)
        self.scored_calls.insert(0,([r["utc"][11:23],r["user_id"],r["tool"],r["decision"],r["request_id"],str(n),score,prediction],detail,r["reason"],r["outcome"]))
        if hasattr(self,"calls_table") and self.calls_table is not None:
            self.calls_button.setEnabled(True)
            self.filter_calls()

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
    app.setWindowIcon(overview.brand_icon())
    win=Window()
    win.showNormal()
    win.raise_()
    win.activateWindow()
    print("Demo is ready. Use Alt+Tab to switch to Demo.",flush=True)
    sys.exit(app.exec())

