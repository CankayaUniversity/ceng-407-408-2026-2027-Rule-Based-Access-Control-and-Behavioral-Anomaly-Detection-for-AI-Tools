import appearance
from controls import offline_tip,Choices
import request_log
from PySide6.QtCore import Qt,QRectF
from PySide6.QtGui import QColor,QPainter,QFont
from PySide6.QtWidgets import QWidget,QToolTip,QDialog,QVBoxLayout,QStackedWidget,QGridLayout,QFrame
from overview import mint,rose,gold,lilac,sub

HELP={
'Settings':[('Account','Your display name appears in the sidebar. It does not change your sign-in, ID or role.'),('Appearance','Choose a light or dark theme and window size. The full-screen shortcut toggles the current window.'),('Keyboard shortcuts','Open the list next to an action and choose one of six combinations. Use Save changes to apply it to your account. Reset shortcuts restores the default keys.')],
'Dashboard':[
('Scope','All sessions reads the local audit log. This sign-in limits totals to requests made since you signed in. Refresh reloads the log.'),
('Access decisions','ALLOW means the request passed the access checks. DENY means the policy or parameter check blocked it. The chart shows their shares.'),
('Active sessions',' scores sessions with at least two calls. Denied calls count. Flags are advisory.')],
'Request Console':[('Choose a tool','Open the searchable tool list and select an operation. Inspect the JSON preview, then press Send request. Only use sample text.')],
'Live Monitor':[('Session activity','Search or filter calls from the current MCP session. Select a row for details. For earlier sessions use Activity Logs.'),('Request trace','Follow the tool call, access decision and response. ALLOW means the check passed. The operation can still fail. DENY blocks the call.')],
'Access Policies':[('Add a tool','Choose Add tool, enter a unique name and select a text operation. Continue to the rule editor. New tools start denied. The next call opens a new session.'),
('Edit rules','Select a tool and apply a permission. REMOVE restores default denial. Changes apply to subsequent calls.'),
('Constraints','File restrictions and numeric limits remain active even when a tool is allowed. Model scores do not change permissions.')],
'Activity Logs':[
('Find a request','Search by user ID, session, tool, time or reason. Combine tool and decision filters. Select a row for details. A and U identify admin and user requests. L marks archived calls with no account ID. Open ALLOW or DENY for subfilters.'),
('Which requests appear?','Admin sees all local sessions. User sees only this sign-in. Times are UTC and the newest requests appear first.'),
('Read a decision','Tool identifies the operation. Reason explains the policy or input check. Check is the duration of the rule check in milliseconds.'),
('Session','The session ID groups requests handled by the same local server process.')],
'Behavior Analysis':[
('Live MCP session','The model applies an API-trained forest to session features. The first request has no interval. Subsequent requests update the session prediction. Access decisions remain independent.'),
('Offline test','The balanced sample comes from test.csv. Its match rate measures agreement with those labels only. It does not establish live MCP accuracy.'),
('Anomaly score','Each bar shows the score for the predicted class. Green means normal and rose means anomalous. Hover for both class scores.'),
('Prediction matrix','Rows are reference labels and columns are predictions. A normal row flagged anomalous is a false alarm. A missed anomaly is an anomalous row predicted normal.'),
('Sample details','Source row is the original zero-based CSV index. API sequence length can be fractional in aggregate records. MCP uses the observed call count. Uniqueness is distinct tools divided by calls for MCP. Duration is shown in seconds and converted to minutes for the model.')]}
def help_dialog(win,label,button):
    title=win.title.text()
    d=QDialog(win)
    d.setWindowTitle('Help | '+title)
    d.setMinimumWidth(500)
    layout=QVBoxLayout(d)
    layout.setContentsMargins(24,22,24,22)
    layout.setSpacing(10)
    layout.addWidget(label('HELP    /    '+title.upper(),14,lilac,True))
    for head,body in HELP[title]:
        layout.addWidget(label(head,16,bold=True))
        line=label(body,14,'#c2cee5')
        line.setWordWrap(True)
        line.setFixedWidth(465)
        layout.addWidget(line)
    layout.addWidget(button('Got it',d.accept),0,Qt.AlignRight)
    d.setAttribute(Qt.WA_DeleteOnClose)
    appearance.restyle(d)
    d.open()
    appearance.caption(d)

class Scores(QWidget):
    def __init__(self,rows,tips):
        super().__init__()
        self.rows=rows
        self.tips=tips
        self.setMouseTracking(True)
        self.setMinimumHeight(114)
        self.setAccessibleName('Anomaly scores by sample row. Numeric values in Sample details.')
    def paintEvent(self,event):
        p=QPainter(self)
        p.setRenderHint(QPainter.Antialiasing)
        f=QFont('Segoe UI')
        f.setPixelSize(13 if appearance.light else 12)
        f.setBold(appearance.light)
        p.setFont(f)
        w=self.width()-43
        h=self.height()-18
        for v in (0,.5,1):
            y=int(9+h*(1-v))
            p.setPen(tone('#32415f'))
            p.drawLine(42,y,self.width(),y)
            p.setPen(tone(sub))
            p.drawText(0,y+4,f'{v:.0%}')
        step=w/len(self.rows)
        for j,(_,score,pred) in enumerate(self.rows):
            p.setPen(Qt.NoPen)
            height=h*(score if pred else 1-score)
            p.setBrush(tone(rose if pred else mint))
            p.drawRoundedRect(QRectF(43+j*step+step*.14,9+h-height,step*.72,height),2,2)
        p.end()
    def mouseMoveEvent(self,e):
        x=e.position().x()-43
        if x<0:
            QToolTip.hideText()
            return
        i=min(len(self.rows)-1,int(x*len(self.rows)/(self.width()-43)))
        idx,score,pred=self.rows[i]
        QToolTip.showText(e.globalPosition().toPoint(),self.tips[i],self)
    def leaveEvent(self,event):
        QToolTip.hideText()

def open_calls(win):
    win.calls_dialog.open()
    appearance.caption(win.calls_dialog)

def render(win,page,sample,box,button,label,table,fill):
    live=box(True,horizontal=True)
    win.scored_calls=[]
    win.calls_table=None
    win.live_card=live
    info=box()
    info.add(label('LIVE MCP SESSION',12,lilac,True))
    win.pred=label('Waiting for a request' if win.model is not None else 'Model unavailable',19,bold=True)
    info.add(win.pred)
    win.window_note=label('Send two requests to begin session scoring.',13,sub)
    info.add(win.window_note)
    live.add(info,1)
    win.live_score=label('—',26,lilac,True)
    score=box()
    score.add(label('Anomaly score',13,sub))
    score.add(win.live_score)
    score.setToolTip('Current MCP session. This score is advisory and cannot block access.')
    live.add(score)
    win.calls_button=button('Requests',lambda:open_calls(win),'flat')
    live.add(win.calls_button)
    page.add(live)
    win.calls_dialog=QDialog(page)
    win.calls_dialog.setWindowTitle("Live requests")
    win.calls_dialog.resize(960,540)
    layout=QVBoxLayout(win.calls_dialog)
    layout.setContentsMargins(20,20,20,20)
    layout.addWidget(label("Requests from this sign-in",19,bold=True))
    layout.addWidget(label("Hover for parameters. Each score describes the session up to that request.",14,sub))
    def filter_calls(*_):
        entries=[(v,t) for v,t,reason,outcome in win.scored_calls if request_log.matches(win.call_filters,v,v[2],v[3],v[-1],reason,outcome)]
        fill(win.calls_table,[v for v,t in entries])
        win.call_count.setText(f"{len(entries)} of {len(win.scored_calls)} requests")
        for i,(v,hint) in enumerate(entries):
            for j in range(len(v)):
                item=win.calls_table.item(i,j)
                item.setToolTip(hint)
                if j>=6 and v[-1]!="Pending":item.setForeground(tone(rose if v[-1]=="Anomalous" else mint))
    win.filter_calls=filter_calls
    win.call_filters=request_log.filters(layout.addWidget,box,button,filter_calls,True)
    win.call_count=label("",13,sub)
    layout.addWidget(win.call_count)
    win.calls_table=table(["Time (UTC)","User ID","Tool","Access","Request ID","Calls","Score","Prediction"])
    layout.addWidget(win.calls_table)
    layout.addWidget(button("Close",win.calls_dialog.close,"flat"),0,Qt.AlignRight)
    win.calls_button.setEnabled(False)
    summary=box(True,horizontal=True)
    win.analysis_scope=Choices(['All sessions','This sign-in'])
    summary.add(win.analysis_scope)
    win.session_values=[]
    for title,c in [('Normal sessions',mint),('Unusual sessions',gold),('Anomaly rate',lilac)]:
        col=box()
        col.add(label(title,13,sub))
        val=label('-',17,c,True)
        win.session_values.append(val)
        col.add(val)
        summary.add(col,1)
    win.analysis_scope.currentIndexChanged.connect(lambda:refresh_sessions(win))
    page.add(summary)

def refresh_sessions(win):
    from dashboard import summarize
    rows=win.account.rows if win.analysis_scope.currentIndex() else win.account.logs()
    flags,count=summarize(rows,win.model,getattr(win,'cols',[]))
    values=['-']*3 if flags is None else [str(count-flags),str(flags),f'{flags/count:.1%}' if count else '-']
    for w,v in zip(win.session_values,values):w.setText(v)

def render_sample(win,page,sample,predictions,scores,box,label,table,fill):
    pairs=list(zip(sample.behavior_label,predictions))
    matrix=[[sum(a==i and b==j for a,b in pairs) for j in (0,1)] for i in (0,1)]
    tn,fp=matrix[0]
    fn,tp=matrix[1]
    hits=tp+tn
    title=box(horizontal=True)
    title.add(label('API test · ',19,bold=True))
    title.add(label(f'{len(sample)} of 335 test rows',14,sub))
    title.space()
    tabs=QStackedWidget()
    switch=Choices(['Charts','Sample details'])
    switch.currentIndexChanged.connect(tabs.setCurrentIndex)
    title.add(switch)
    page.add(title)
    cards=box(horizontal=True)
    for key,value,color,hint in [
        ('Sample accuracy',f'{hits/len(sample):.1%}',lilac,'Correct predictions divided by sample size.'),
        ('Correct',f'{hits} / {len(sample)}',mint,'Predictions matching the reference label.'),
        ('False alarms',fp,gold,'Normal records predicted anomalous.'),
        ('Missed anomalies',fn,rose,'Anomalous records predicted normal.')]:
        card=box(True)
        card.layout().setContentsMargins(15,12,15,12)
        card.layout().setSpacing(4)
        card.add(label(key,14,sub))
        card.add(label(str(value),23,color,True))
        card.setToolTip(hint)
        cards.add(card,1)
    page.add(cards)
    charts=box(horizontal=True)
    plot=box(True)
    plot.add(label('Predicted class and score',16,bold=True))
    tips=[offline_tip(idx,r,s,y) for (idx,r),s,y in zip(sample.iterrows(),scores,predictions)]
    win.score_plot=Scores(list(zip(sample.index,scores,predictions)),tips)
    plot.add(win.score_plot,1)
    legend=box(horizontal=True)
    legend.add(label('●  Normal',13,mint))
    legend.add(label('●  Anomalous',13,rose))
    legend.space()
    plot.add(legend)
    explain=label("Height shows the predicted class score. Hover for both scores.",13,sub)
    explain.setWordWrap(True)
    plot.add(explain)
    charts.add(plot,6)
    panel=box(True)
    panel.add(label('Prediction matrix',16,bold=True))
    grid=QGridLayout()
    grid.setSpacing(6)
    names=['Normal','Anomalous']
    grid.addWidget(label('Actual ↓',12,sub),0,0)
    for i,name in enumerate(names):
        grid.addWidget(label(name,13,sub),i+1,0)
        head=label(name,13,sub)
        head.setAlignment(Qt.AlignCenter)
        grid.addWidget(head,0,i+1)
        for j,n in enumerate(matrix[i]):
            cell=label(str(n))
            cell.setAlignment(Qt.AlignCenter)
            cell.setMinimumHeight(36)
            bg,fg=('#153c3d',mint) if i==j else (('#4b2539',rose) if n else ('#202c45',sub))
            cell.setStyleSheet(f'background:{bg};color:{fg};border-radius:8px;font-size:19px;font-weight:600')
            cell.setToolTip(f'{n} actual {name.lower()} records predicted {names[j].lower()}')
            grid.addWidget(cell,i+1,j+1)
    grid.setColumnStretch(1,1)
    grid.setColumnStretch(2,1)
    panel.layout().addLayout(grid,1)
    panel.add(label('Columns show predictions',13,sub))
    charts.add(panel,5)
    tabs.addWidget(charts)
    results=table(['Row','Length','Gap (s)','Time (s)','Unique','Label','Prediction','Score'])
    fill(results,[[str(idx),f"{r['sequence_length(count)']:.3f}",f"{r['inter_api_access_duration(sec)']:.3f}",f"{r['vsession_duration(min)']*60:.2f}",f"{r['api_access_uniqueness']:.1%}",names[int(r.behavior_label)],names[int(y)],f'{s:.2%}'] for (idx,r),y,s in zip(sample.iterrows(),predictions,scores)])
    for j,hint in enumerate(['Source CSV index','Sequence length','Mean interval','Duration in seconds','API uniqueness','Reference class','Model output','Anomalous class score']):
        results.horizontalHeaderItem(j).setToolTip(hint)
    for i,y in enumerate(predictions):
        for j in range(8):results.item(i,j).setToolTip(tips[i])
        for j in (6,7): results.item(i,j).setForeground(tone(rose if y else mint))
    win.results=results
    win.analysis_tabs=tabs
    tabs.addWidget(results)
    page.add(tabs,1)
    page.add(label(f'{tn+fp} normal and {tp+fn} anomalous labels. These results apply only to the offline sample.',13,sub))

def tone(c): return QColor(appearance.color(c))
