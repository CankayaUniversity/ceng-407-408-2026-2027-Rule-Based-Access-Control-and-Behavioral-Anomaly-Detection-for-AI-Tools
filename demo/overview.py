import appearance
from controls import Choices
from PySide6.QtCore import Qt,QRectF,QSize
from PySide6.QtGui import QPainter,QColor,QFont,QIcon,QPixmap
from PySide6.QtSvg import QSvgRenderer
from PySide6.QtWidgets import QWidget,QLabel,QVBoxLayout,QHBoxLayout,QFrame,QPushButton,QComboBox,QHeaderView
from dashboard import CONFIG,summarize
from engine import TOOLS

mint,rose,lilac,gold,sub='#53dfbb','#ff8397','#b29aff','#ffc46b','#a4b1cc'
paths={
'Settings':'M3 6h5m4 0h9M3 12h10m4 0h4M3 18h3m4 0h11M8 4h4v4H8zM13 10h4v4h-4zM6 16h4v4H6z',
'Dashboard':'M3 3h7v7H3z M14 3h7v7h-7z M3 14h7v7H3z M14 14h7v7h-7z',
'Live Monitor':'M2 12h5l3-8 4 16 3-8h5',
'Request Console':'M4 6l6 6-6 6 M13 18h7',
'Access Policies':'M12 2l9 4v6q0 6-9 10-9-4-9-10V6z M8 12l3 3 5-6',
'Activity Logs':'M8 5h13M8 12h13M8 19h13M3 5h1M3 12h1M3 19h1',
'Behavior Analysis':'M4 20V10M10 20V4M16 20v-7M22 20V7',
'Allowed':'M4 12l5 5L20 6','Denied':'M6 6l12 12M6 18L18 6',
'Refresh':'M21 4v6h-6 M21 10a9 9 0 1 0-1 7',
'Requests':'M3 7h17l-4-4M21 17H4l4 4',
'Active sessions':'M12 3L2 21h20z M12 10v4M12 17v.1'}
def icon(name,color=sub,tile=False):
    bg=f'<rect width="32" height="32" rx="9" fill="{color}" opacity=".14"/>' if tile else ''
    svg=f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="-4 -4 32 32"><g transform="translate(-4 -4)">{bg}</g><path d="{paths[name]}" fill="none" stroke="{color}" stroke-width="2" stroke-linecap="round" stroke-linejoin="round"/></svg>'
    pix=QPixmap(96,96)
    pix.fill(Qt.transparent)
    paint=QPainter(pix)
    QSvgRenderer(svg.encode()).render(paint)
    paint.end()
    return QIcon(pix)

class Plot(QWidget):
    def __init__(self,tools=False):
        super().__init__()
        self.tools=tools
        self.setMinimumSize(295,135)
        self.rows=[]
        self.setToolTip('Share of all requests by MCP tool.' if tools else 'Access decisions come from policy and parameter checks, independently of model flags.')
    def paintEvent(self,event):
        p=QPainter(self)
        p.setRenderHint(QPainter.Antialiasing)
        w,h=self.width(),self.height()
        n=len(self.rows)
        def text(x,y,width,value,color=sub,size=14,bold=False,align=Qt.AlignLeft):
            font=QFont('Segoe UI')
            font.setPixelSize(size)
            font.setBold(bold or appearance.light)
            p.setFont(font)
            p.setPen(tone(color))
            p.drawText(QRectF(x,y-13,width,26),align|Qt.AlignVCenter,value)
        def rect(x,y,width,height,color):
            p.setPen(Qt.NoPen)
            p.setBrush(tone(color))
            p.drawRoundedRect(QRectF(x,y,width,height),min(4,width/2),min(4,width/2))
        if self.tools:
            from collections import Counter
            totals=Counter(r['tool'] for r in self.rows)
            groups=sorted([(key,totals[key]) for key in TOOLS],key=lambda x:-x[1])
            if len(groups)>3: groups=groups[:2]+[('Other tools',sum(x[1] for x in groups[2:]))]
            for i,((key,count),color) in enumerate(zip(groups,[lilac,'#62c9fa',mint])):
                y=(i+.5)*h/3
                text(0,y-8,w,key,'#e7edff')
                text(0,y-8,w,str(count),color,15,True,Qt.AlignRight)
                rect(0,y+9,w,7,'#293551')
                if count: rect(0,y+9,w*count/n,7,color)
        else:
            a=sum(r['decision']=='ALLOW' for r in self.rows)
            from PySide6.QtGui import QPen
            d=min(h-20,w*.39,180)
            x=(w*.45-d)/2
            area=QRectF(x,(h-d)/2,d,d)
            p.setPen(QPen(tone(rose if n else '#2b3857'),13))
            p.drawEllipse(area)
            if a:
                p.setPen(QPen(tone(mint),13))
                p.drawArc(area,1440,-round(5760*a/n))
            text(x,h/2-8,d,f'{a/n:.0%}' if n else '—','#f4f6ff',22,True,Qt.AlignCenter)
            text(x,h/2+14,d,'Allow rate',sub,12,False,Qt.AlignCenter)
            for i,(name,count,color) in enumerate([('Allowed',a,mint),('Denied',n-a,rose)]):
                y=h/2-22+i*44
                rect(w*.51,y-4,8,8,color)
                text(w*.51+15,y,74,name)
                text(0,y,w-4,f'{count/n:.1%}' if n else '—',color,14,True,Qt.AlignRight)
        p.end()

def build(win,box,label,button,table):
    page=box()
    toolbar=box(horizontal=True)
    win.scope=Choices(['All sessions','This sign-in'])
    toolbar.add(win.scope)
    toolbar.space()
    win.stamp=label('',13,sub)
    toolbar.add(win.stamp)
    refresh=button('Refresh',win.refresh_dashboard,'flat')
    refresh.setIcon(icon('Refresh'))
    toolbar.add(refresh)
    page.add(toolbar)
    stats=box(horizontal=True)
    win.values=[]
    for key,color,hint in [
        ('Requests',lilac,'Total logged calls in this view.'),
        ('Allowed',mint,'Calls permitted after checking the policy and arguments.'),
        ('Denied',rose,'Blocked calls, including invalid inputs.'),
        ('Active sessions',gold,'Distinct sessions with requests in the last 5 minutes.')]:
        card=box(True)
        card.layout().setContentsMargins(15,12,15,12)
        card.layout().setSpacing(4)
        card.setToolTip(hint)
        row=box(horizontal=True)
        row.add(label(key,14,sub,True))
        row.space()
        badge=QLabel()
        badge.setPixmap(icon(key,color,True).pixmap(30,30))
        row.add(badge)
        card.add(row)
        value=label('0',27,color,True)
        win.values.append(value)
        card.add(value)
        stats.add(card,1)
    page.add(stats)
    charts=box(horizontal=True)
    win.plots=[]
    for i,title in enumerate(['Access decisions','Requests by tool']):
        card=box(True)
        card.add(label(title,17,bold=True))
        plot=Plot(bool(i))
        win.plots.append(plot)
        card.add(plot,1)
        charts.add(card,1)
    page.add(charts,5)
    card=box(True)
    row=box(horizontal=True)
    row.add(label('Recent requests',17,bold=True))
    row.space()
    link=button('View logs  →',lambda:win.goto(4),'link')
    row.add(link)
    card.add(row)
    win.latest=table(['Request ID','Time (UTC)','User ID','Tool','Decision','Rule check'])
    win.latest.setMinimumHeight(90)
    card.add(win.latest,1)
    win.empty=box()
    win.empty.space()
    for msg,size,color in [('No requests yet',18,'#e8eeff'),('Try a calculator request to see how the access policy works.',14,sub)]:
        line=label(msg,size,color,size==18)
        line.setAlignment(Qt.AlignCenter)
        win.empty.add(line)
    quick=box(horizontal=True)
    quick.space()
    def prepare():
        win.tool.setCurrentText('calculator')
        win.goto(2)
    quick.add(button('Open calculator',prepare,'flat'))
    quick.space()
    win.empty.add(quick)
    win.empty.space()
    card.add(win.empty,1)
    page.add(card,6)
    win.scope.currentIndexChanged.connect(win.refresh_dashboard)
    return page

def refresh(win):
    from datetime import datetime,timezone
    rows=win.account.rows if win.scope.currentIndex() else win.account.logs()
    n=len(rows)
    allowed=sum(r['decision']=='ALLOW' for r in rows)
    result=active_sessions(rows,datetime.now(timezone.utc))
    for item,v in zip(win.values,[n,allowed,n-allowed,result]): item.setText(str(v))
    for plot in win.plots:
        plot.rows=rows
        plot.update()
    win.stamp.setText(datetime.now(timezone.utc).strftime('Updated %H:%M:%S UTC'))
    win.empty.setVisible(not n)
    win.latest.setVisible(bool(n))
    return [[r['request_id'],r['utc'][:19].replace('T',' '),r["user_id"]] + win.format_row(r)[1:] for r in rows[-CONFIG['recent_rows']:][::-1]]

def tone(c): return QColor(appearance.color(c))

def active_sessions(rows,now):
    from datetime import datetime,timezone
    active=set()
    for row in rows:
        try:stamp=datetime.fromisoformat(row['utc'])
        except (ValueError,TypeError):continue
        if stamp.tzinfo is None:stamp=stamp.replace(tzinfo=timezone.utc)
        if 0<=(now-stamp).total_seconds()<300:active.add(row['session'])
    return len(active)

def brand_icon():
    svg=b"""<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 80 80">
    <defs><linearGradient id="s" x1="0" y1="0" x2="0.9" y2="1"><stop stop-color="#b49aff"/><stop offset="0.55" stop-color="#7955eb"/><stop offset="1" stop-color="#4631a3"/></linearGradient></defs>
    <path d="M40 4L70 15V35Q70 61 40 76Q10 61 10 35V15Z" fill="url(#s)" stroke="#bdaaff" stroke-width="1.8"/>
    <path d="M40 12L63 21V35Q63 55 40 68Q17 55 17 35V21Z" fill="#171639"/>
    <path d="M26 47V29L40 42L54 29V47" fill="none" stroke="#f4f1ff" stroke-width="5" stroke-linecap="round" stroke-linejoin="round"/>
    <circle cx="40" cy="53" r="3" fill="#72e6c4"/></svg>"""
    icon=QIcon()
    for size in (32,64,144,216):
        pix=QPixmap(size,size)
        pix.fill(Qt.transparent)
        painter=QPainter(pix)
        QSvgRenderer(svg).render(painter)
        painter.end()
        icon.addPixmap(pix)
    return icon
