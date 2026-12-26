from html import escape
from PySide6.QtCore import Signal,Qt
from PySide6.QtWidgets import QFrame,QHBoxLayout,QPushButton,QButtonGroup

class Choices(QFrame):
    currentIndexChanged=Signal(int)
    currentTextChanged=Signal(str)
    def __init__(self,items,labels=None,hints=None):
        super().__init__()
        self.items=list(items)
        self.group=QButtonGroup(self)
        row=QHBoxLayout(self)
        row.setContentsMargins(4,4,4,4)
        row.setSpacing(4)
        self.setObjectName('segments')
        self.setStyleSheet("""
        QFrame#segments{background:#0c1429;border:1px solid #303e5f;border-radius:11px}
        QPushButton#segment{background:transparent;border:1px solid transparent;color:#bac8df;padding:6px 10px;font-size:14px;font-weight:600;border-radius:7px}
        QPushButton#segment:hover{background:#222e4a;color:white}
        QPushButton#segment:checked{background:#423475;color:#efeaff;border-color:#9578f2}
        QPushButton#segment:focus{border-color:#c7baff}
        QPushButton#segment[math="true"]{font-size:20px;padding:1px 4px}
        """)
        for i,name in enumerate(labels or self.items):
            b=QPushButton(name)
            b.setObjectName('segment')
            b.setCheckable(True)
            b.setCursor(Qt.PointingHandCursor)
            b.setMinimumHeight(34)
            if self.items[0]=='+':
                b.setProperty('math',True)
                b.setMinimumWidth(35)
            if hints:
                b.setToolTip(hints[i])
                b.setAccessibleName(hints[i])
            self.group.addButton(b,i)
            row.addWidget(b,1)
        self.group.button(0).setChecked(True)
        self.group.idToggled.connect(self.changed)
    def changed(self,i,on):
        if on:
            self.currentIndexChanged.emit(i)
            self.currentTextChanged.emit(self.items[i])
    def currentIndex(self): return self.group.checkedId()
    def currentText(self): return self.items[self.currentIndex()]
    def setCurrentIndex(self,i): self.group.button(i).setChecked(True)
    def setCurrentText(self,text): self.setCurrentIndex(self.items.index(text))

def tip(title,score,flag,lines):
    color='#ff8397' if flag else '#53dfbb'
    result='Anomalous' if flag else 'Normal'
    body=''.join(f'<tr><td style="color:#c7d4e9">{escape(str(k))}&nbsp;&nbsp;&nbsp;</td><td align="right" style="color:#f5f8ff;font-weight:600">{escape(str(v))}</td></tr>' for k,v in lines)
    confidence=score if flag else 1-score
    return f'<qt><b style="color:#d5caff">{escape(title)}</b><br><span style="color:{color};font-size:16px"><b>{result} &nbsp; {confidence:.2%}</b></span><br><table cellspacing="3">{body}</table></qt>'

def offline_tip(idx,r,score,flag):
    return tip(f'Offline sample   ·   Row {idx}',score,flag,[
        ('Normal score',f'{1-score:.2%}'),('Anomaly score',f'{score:.2%}'),('Reference label','Anomalous' if r.behavior_label else 'Normal'),
        ('Sequence length',round(r['sequence_length(count)'],4)),
        ('Mean interval',f"{r['inter_api_access_duration(sec)']:.3f} s"),
        ('Duration',f"{r['vsession_duration(min)']*60:.2f} s"),
        ('API uniqueness',f"{r['api_access_uniqueness']:.2%}"),
        ('Source','API Exp 9 / test set')])

def live_tip(r,args,prob,flag,n,row):
    if r['tool']=='calculator':
        detail=f"{args['a']:g} {args['op']} {args['b']:g}"
    elif r['tool']=='write_file':
        detail=f"report.txt ({len(args['content'].encode())} bytes)"
    elif "text" in args:
        detail=f"{len(args['text'].encode())} bytes"
    else:
        detail=args['filename'][:40]
    lines=[('Request ID',r['request_id']),('Anomaly score','Pending' if prob is None else f'{prob:.2%}'),('User ID',r['user_id']),('Latest request',r['tool']),('Parameters',detail),
           ('Time (UTC)',r['utc'][11:23]),('Access',r['decision']),('Calls',n)]
    if row is None:
        return '<qt><b>Pending second call</b><br>'+'<br>'.join(escape(f'{k}  {v}') for k,v in lines)+'</qt>'
    return tip('MCP session / Exp 9',prob,flag,lines+[
        ('Mean interval',f"{row['inter_api_access_duration(sec)']:.3f} s"),
        ('Duration',f"{row['vsession_duration(min)']*60:.2f} s"),
        ('Tool uniqueness',f"{row['api_access_uniqueness']:.2%}")])
