from pathlib import Path
import json, os
from collections import defaultdict
from PySide6.QtWidgets import QWidget
from PySide6.QtGui import QPainter, QColor, QPen, QFont
from PySide6.QtCore import Qt, QRectF

ROOT = Path(__file__).resolve().parent
CONFIG = json.loads((ROOT/'settings.json').read_text(encoding='utf-8-sig'))
from datetime import datetime
COLS=['inter_api_access_duration(sec)','vsession_duration(min)','sequence_length(count)','api_access_uniqueness']
BASE = ROOT / 'exp9'
SIZE = CONFIG['per_class']

def features(rows):
    n=len(rows)
    if n<2: return None
    times=[datetime.fromisoformat(r['utc']) for r in rows]
    duration=(max(times)-min(times)).total_seconds()
    return dict(zip(COLS,[duration/(n-1),duration/60,n,len({r['tool'] for r in rows})/n]))

def summarize(rows, model, columns):
    groups=defaultdict(list)
    for r in rows:
        groups[r['session']].append(r)
    inputs=[features(g) for g in groups.values() if len(g)>=2]
    if model is None: return None,len(inputs)
    if not inputs: return 0,0
    import pandas as pd
    return int(sum(model.predict(pd.DataFrame(inputs)[columns])==1)),len(inputs)

class Ring(QWidget):
    def __init__(self):
        super().__init__()
        self.setMinimumSize(146,146)
        self.values = (0,0)
        self.setToolTip('Share of requests allowed by the access policy. Model flags are separate.')

    def paintEvent(self,event):
        p = QPainter(self)
        p.setRenderHint(QPainter.Antialiasing)
        a,d = self.values
        size = min(self.width(),self.height())-26
        area = QRectF((self.width()-size)/2,(self.height()-size)/2,size,size)
        p.setPen(QPen(QColor('#ff827f' if a+d else '#303c60'),14))
        p.drawEllipse(area)
        if a:
            p.setPen(QPen(QColor('#70eab3'),14))
            p.drawArc(area,1440,-round(5760*a/(a+d)))
        p.setPen(QColor('#f2f4ff'))
        p.setFont(QFont('Segoe UI',16,QFont.Bold))
        p.drawText(area,Qt.AlignCenter,f'{a/(a+d):.1%}' if a+d else '—')
        p.end()
