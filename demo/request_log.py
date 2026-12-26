from PySide6.QtWidgets import QLineEdit,QHeaderView,QAbstractItemView
from PySide6.QtCore import Qt
from controls import Choices
from picker import Picker
from catalog import TOOLS
from overview import sub,lilac

SCROLL="""
QScrollBar:vertical{background:#10192e;width:10px;margin:0;border:none}
QScrollBar:horizontal{background:#10192e;height:10px;margin:0;border:none}
QScrollBar::handle:vertical{background:#465477;border-radius:4px;min-height:32px;margin:1px}
QScrollBar::handle:horizontal{background:#465477;border-radius:4px;min-width:32px;margin:1px}
QScrollBar::handle:hover{background:#9277e6}
QScrollBar::add-line,QScrollBar::sub-line{width:0;height:0;background:transparent;border:none}
QScrollBar::add-page,QScrollBar::sub-page{background:transparent}
"""

from PySide6.QtWidgets import QPushButton,QMenu
from PySide6.QtCore import Signal
class Decisions(QPushButton):
    currentIndexChanged=Signal(int)
    keys=['All decisions','ALLOW','DENY']
    def __init__(self):
        super().__init__('All decisions')
        self.index=0
        self.child=''
        self.groups=[['Completed','Already exists','Unavailable','Unrecorded'],['Explicit denial','Default denial','Invalid parameters','Not on allowlist']]
        from PySide6.QtWidgets import QFrame,QVBoxLayout
        self.popup=QFrame(self,Qt.Popup)
        self.popup.setObjectName("panel")
        layout=QVBoxLayout(self.popup)
        self.tabs=Choices(['ALLOW','DENY'])
        self.options=[]
        for i in range(6):
            if i==1:layout.addWidget(self.tabs)
            b=QPushButton()
            b.setObjectName('flat')
            b.clicked.connect(lambda checked=False,j=i:self.pick(j))
            self.options.append(b)
            layout.addWidget(b)
        self.tabs.currentIndexChanged.connect(self.populate)
        self.clicked.connect(self.open_choices)
    def populate(self,*_):
        i=self.tabs.currentIndex()
        for b,t in zip(self.options,['All decisions',['All allowed requests','All denied requests'][i],*self.groups[i]]):b.setText(t)
    def open_choices(self):
        from PySide6.QtCore import QPoint
        self.tabs.setCurrentIndex(max(0,self.index-1))
        self.populate()
        self.popup.adjustSize()
        pos=self.mapToGlobal(QPoint(0,self.height()+3))
        bounds=self.screen().availableGeometry()
        self.popup.move(min(pos.x(),bounds.right()-self.popup.width()),min(pos.y(),bounds.bottom()-self.popup.height()))
        self.popup.show()
    def pick(self,j):
        self.popup.close()
        self.choose(self.tabs.currentIndex()+1 if j else 0,self.options[j].text() if j>1 else '')
    def choose(self,i,child):
        self.index=i
        self.child=child
        self.setText(self.keys[i]+('  /  '+child if child else ''))
        self.currentIndexChanged.emit(i)
    def setCurrentIndex(self,i):self.choose(i,'')
    def currentIndex(self):return self.index
    def currentText(self):return self.keys[self.index]
    def accepts(self,decision,reason,outcome):
        if not self.index:return True
        if self.currentText()!=decision:return False
        if not self.child:return True
        if self.index==1:return outcome==self.child
        return reason.startswith('Invalid ') if self.child=='Invalid parameters' else self.child==reason

def filters(container,box,button,callback,model=False):
    first=box(horizontal=True)
    search=QLineEdit()
    search.setPlaceholderText('Search by request ID, tool, user ID, time or decision' if model else 'Search by request ID, tool, user ID, time, session or reason')
    search.setClearButtonEnabled(True)
    first.add(search,1)
    second=box(horizontal=True)
    tool=Picker(['All tools',*TOOLS])
    decision=Decisions()
    second.add(tool)
    second.add(decision)
    if model:
        prediction=Picker(['All predictions','Normal','Anomalous','Pending'])
        second.add(prediction)
        prediction.currentIndexChanged.connect(callback)
    else:
        prediction=None
    def clear():
        search.clear()
        for c in (tool,decision,prediction):
            if c is not None:c.setCurrentIndex(0)
    second.hide()
    toggle=button("Show filters",lambda:second.setVisible(toggle.isChecked()),"flat")
    toggle.setAccessibleName("Filters")
    toggle.setCheckable(True)
    def title(*_):
        n=sum(c.currentIndex()>0 for c in (tool,decision,prediction) if c is not None)
        toggle.setText(("Hide filters" if toggle.isChecked() else "Show filters")+(f" ({n})" if n else ""))
    toggle.toggled.connect(title)
    for c in (tool,decision,prediction):
        if c is not None:c.currentIndexChanged.connect(title)
    first.add(toggle)
    first.add(button('Clear' ,clear,'flat'))
    container(first)
    container(second)
    search.textChanged.connect(callback)
    tool.currentIndexChanged.connect(callback)
    decision.currentIndexChanged.connect(callback)
    return search,tool,decision,prediction

def matches(controls,values,tool,decision,prediction=None,reason="",outcome=""):
    import re
    search,t,d,p=controls
    return ((not t.currentIndex() or t.currentText()==tool)
            and d.accepts(decision,reason,outcome)
            and (p is None or not p.currentIndex() or p.currentText()==prediction)
            and (search.text().strip().upper() in values if re.fullmatch('[AUCL][0-9]+',search.text().strip().upper()) else search.text().strip().casefold() in ' '.join(values).casefold()))

def logs(win,box,button,label,table,fill,live=False):
    if live:
        from types import SimpleNamespace
        host=win
        win=host.live_log=SimpleNamespace(admin=host.admin)
    page=box(True)
    top=box(horizontal=True)
    top.add(label('Session activity' if live else ('All local sessions' if win.admin else 'This sign-in only'),16,lilac,True))
    top.space()
    win.match_count=label('',14,sub)
    top.add(win.match_count)
    top.add(button('Refresh',lambda:win.load_log(),'flat'))
    page.add(top)
    win.log_rows=[]
    def apply(*_):
        win.visible_logs=[]
        rows=[]
        for r in win.log_rows:
            fields=[r['request_id'],r['user_id'],r['utc'][:19].replace('T',' '),r['tool'],r['decision'],f"{float(r['check_us'])/1000:.3f} ms",r['reason']]
            if matches(win.log_filters,fields+[r['session']],r['tool'],r['decision'],reason=r['reason'],outcome=r['outcome']):
                rows.append(fields)
                win.visible_logs.append(r)
        fill(win.history,rows)
        win.match_count.setText(f'{len(rows)} of {len(win.log_rows)} requests')
        for i,r in enumerate(win.visible_logs):
            for j,v in enumerate(rows[i]):
                win.history.item(i,j).setToolTip(f"{v}   /   Reason: {r['reason']}   /   Session {r['session']}")
        if rows: win.history.selectRow(0)
        detail()
    win.log_filters=filters(page.add,box,button,apply)
    win.history=table(['Request ID','User ID','Time (UTC)','Tool','Decision','Check','Reason'])
    win.history.horizontalHeader().setSectionResizeMode(2,QHeaderView.ResizeToContents)
    win.history.setSelectionMode(QAbstractItemView.SingleSelection)
    page.add(win.history,1)
    info=label('',14,sub)
    info.setWordWrap(True)
    info.setStyleSheet('background:#1b2843;color:#cbd8f4;border-radius:9px;padding:12px;font-size:14px')
    details=box(horizontal=True)
    win.log_badge=DecisionBadge()
    details.add(win.log_badge)
    details.add(info,1)
    page.add(details)
    def detail(*_):
        i=win.history.currentRow()
        if i<0 or i>=len(win.visible_logs):
            win.log_badge.hide()
            info.setText('No matching requests. Clear filters or send a request.' if win.log_rows else 'No requests yet. Send a request to see its access decision here.')
            return
        r=win.visible_logs[i]
        win.log_badge.display(r["decision"])
        meaning='Execution result: '+r['outcome'] if r['decision']=='ALLOW' else 'The server blocked this call before execution.'
        info.setText(f"{r['request_id']}   /   {r['user_id']}   /   {r['tool']}   /   {r['decision']}   /   {r['reason']}\n{meaning}\nSession {r['session']}   ·   {r['utc'][:23]} UTC   ·   Policy check {float(r['check_us'])/1000:.3f} ms")
    win.history.itemSelectionChanged.connect(detail)
    def load():
        if live:
            rows=host.account.rows
            win.log_rows=[r for r in reversed(rows) if r['session']==rows[-1]['session']]
        else:
            win.log_rows=win.account.logs()[::-1]
        apply()
    win.load_log=load
    if live:load()
    return page

import appearance
from PySide6.QtWidgets import QStyledItemDelegate,QLabel,QStyleOptionViewItem,QStyle
from PySide6.QtGui import QColor,QPainter
from PySide6.QtCore import QRect

def decision_colors(value):
    return ('#153c3d','#70eab3') if value=='ALLOW' else ('#4b2539','#ff8397')
class DecisionBadge(QLabel):
    def __init__(self):
        super().__init__()
        self.setFixedHeight(29)
        self.hide()
    def display(self,value):
        bg,fg=decision_colors(value)
        self.setStyleSheet(f'background:{bg};color:{fg};font-weight:700;border-radius:7px;padding:4px 11px')
        appearance.restyle(self)
        self.setText(value)
        self.show()

class DecisionDelegate(QStyledItemDelegate):
    def paint(self,painter,option,index):
        value=index.data()
        if value not in ('ALLOW','DENY'):return super().paint(painter,option,index)
        opt=QStyleOptionViewItem(option)
        self.initStyleOption(opt,index)
        opt.text=''
        opt.widget.style().drawControl(QStyle.CE_ItemViewItem,opt,painter,opt.widget)
        bg,fg=decision_colors(value)
        painter.save()
        painter.setRenderHint(QPainter.Antialiasing)
        rect=QRect(0,0,min(78,opt.rect.width()-4),26)
        rect.moveCenter(opt.rect.center())
        painter.setPen(Qt.NoPen)
        painter.setBrush(QColor(appearance.color(bg)))
        painter.drawRoundedRect(rect,7,7)
        painter.setPen(QColor(appearance.color(fg)))
        painter.drawText(rect,Qt.AlignCenter,value)
        painter.restore()
