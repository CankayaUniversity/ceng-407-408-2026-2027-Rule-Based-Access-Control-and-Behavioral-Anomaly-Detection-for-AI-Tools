import re,json
from pathlib import Path
from PySide6.QtWidgets import QApplication,QWidget,QTableWidget,QLineEdit,QGridLayout,QFrame
from PySide6.QtGui import QKeySequence,QColor,QShortcut
from PySide6.QtCore import Qt,QSaveFile,QIODevice
from controls import Choices

light=False
mapping={}
for keys,target in [
('090e20 10162b 0c1429 0b1225 10162e','dfe5ed'),
('121b31 111830 151d37 141f38 16213c 15213b','f0f3f7'),
('202c45 202c49 1b2843 1b2743 222e4a 222a4a 1a2240 292b54 2b3655','e1e7ef'),
('344268 394567 253350 273251 303e5f 2b3959 293551 2b3857 32415f 303956 485573','cbd6e8'),
('342b64 28234e 473875 392f73 423475 302958 3b3666','dddaf1'),
('f2edff f2f4ff dde3fa e7edff f4f6ff edf2ff e2e9fc dbe3f8 e8eeff dee4ff','22314a'),
('99a6c3 a4b1cc b9c5df bac8df b0bfda c2cee5 c9d7f4 c2acff bfc8e6 adbbd6 becbe8 bfccec cbd8f4','40516a'),
('ae96ff b29aff bcaaff e3d8ff efeaff bfa6ff','503c99'),
('70eab3 53dfbb 72e6c4','007557'),('ff827f ff8397','bd2851'),
('ffc46b','995300'),('153c3d','d6f5ec'),('4b2539','ffe2e9'),('62c9fa 74cbff','126898')]:
    for key in keys.split():mapping['#'+key]='#'+target
def color(c):
    return mapping.get(c.lower(),c) if light and isinstance(c,str) else c
def css(text):
    if not light:return text
    text=text.replace('font-weight:400','font-weight:600').replace('font-weight:650','font-weight:700')
    text=re.sub(r'font-size:(12|13|14)px',lambda m:f"font-size:{int(m.group(1))+1}px",text)
    return re.sub(r'#[0-9a-fA-F]{6}',lambda m:color(m.group()),text).replace('color:white','color:#37216d')
def caption(widget):
    """Use Windows 11 caption colors without replacing native window controls."""
    import sys
    if sys.platform!='win32' or QApplication.platformName()!='windows':return
    import ctypes
    def rgb(value):
        return int.from_bytes(bytes.fromhex(value),'little')
    handle=ctypes.c_void_p(int(widget.winId()))
    dwm=ctypes.windll.dwmapi
    attrs={20:int(not light),34:rgb('cbd6e8' if light else '303e5f'),
           35:rgb('dfe5ed' if light else '090e20'),36:rgb('22314a' if light else 'f2f4ff')}
    widget.caption_status={}
    for attr,value in attrs.items():
        val=ctypes.c_uint32(value)
        widget.caption_status[attr]=dwm.DwmSetWindowAttribute(handle,attr,ctypes.byref(val),4)

def restyle(root):
    for w in [root,*root.findChildren(QWidget)]:
        current=w.styleSheet()
        if current:
            if getattr(w,'_rendered',None)!=current:w._original=current
            w._rendered=css(w._original)
            if current!=w._rendered:w.setStyleSheet(w._rendered)
        if isinstance(w,QTableWidget):
            for i in range(w.rowCount()):
                for j in range(w.columnCount()):
                    item=w.item(i,j)
                    if item is None:continue
                    c=item.data(Qt.UserRole+17)
                    if not c:
                        c=item.foreground().color().name()
                        item.setData(Qt.UserRole+17,c)
                    item.setForeground(QColor(color(c)))
    root.update()
def theme(win,mode):
    global light
    light=mode=='Light'
    extra='''QComboBox::drop-down{width:32px;border:none;background:transparent}
    QComboBox::down-arrow{image:none;width:0;height:0}
    QComboBox{padding-right:32px}

    QLineEdit:focus{border-color:#9675e6}
    '''
    if light:
        extra+='''QPushButton#nav:checked{color:#432689;font-weight:700}
        QLabel,QLineEdit,QComboBox,QPushButton,QListWidget,QMenu,QTableWidget,QHeaderView::section{font-weight:600}
        QTableWidget,QPushButton#nav{font-size:15px}
        QHeaderView::section{font-size:14px;color:#203456}
        QPushButton#accent,QPushButton#accent:hover{color:white}
        QTableWidget{selection-color:#36216c}
        QLineEdit,QComboBox{background:#f7f8fa;border-color:#bcc7d7}
        QPushButton#accent{background:#604ca7;border-color:#59469d}
        QPushButton#accent:hover{background:#534094}
        QLineEdit{placeholder-text-color:#65738a}
        QScrollBar:vertical,QScrollBar:horizontal{background:#edf1f8}
        QScrollBar::handle{background:#adbbd2}
        '''
    extra+='QToolTip{background:#18253d;color:#f4f7ff;border:1px solid #586982;border-radius:8px;padding:11px;font-size:14px;font-weight:500}'
    if light:extra+='QToolTip{background:#e4ebf5;color:#15263d}'
    QApplication.instance().setStyleSheet(css(win.base_style)+extra)
    restyle(win)
    if win.isVisible():caption(win)
    if hasattr(win,'refresh_preview') and win.account:win.refresh_preview()

DEFAULT={'New request':'Ctrl+N','Live Monitor':'Ctrl+1','Activity Logs':'Ctrl+L','Settings':'Ctrl+,','Full screen':'F11','Help':'F1'}
PRESETS={
    'New request':['Ctrl+N','Ctrl+R','Ctrl+Shift+N','Alt+N','Alt+1','F2'],
    'Live Monitor':['Ctrl+1','Ctrl+M','Ctrl+Shift+M','Alt+M','Alt+2','F3'],
    'Activity Logs':['Ctrl+L','Ctrl+2','Ctrl+Shift+L','Alt+L','Alt+3','F6'],
    'Settings':['Ctrl+,','Ctrl+3','Ctrl+Shift+S','Alt+S','Alt+5','F7'],
    'Full screen':['F11','Ctrl+F','Ctrl+Shift+F','Alt+Enter','Alt+F','F9'],
    'Help':['F1','Ctrl+H','Ctrl+Shift+H','Alt+H','Alt+6','F8']}
def read(win):
    win.pref_path=Path(__file__).with_name('preferences_'+win.account.user_id+'.json')
    try: data=json.loads(win.pref_path.read_text(encoding='utf8'))
    except (OSError,ValueError):data={}
    win.prefs={'name':data.get('name',win.account.role),'theme':data.get('theme','Dark'),'mode':data.get('mode','Windowed'),'keys':{**DEFAULT,**data.get('keys',{})}}

def screen(win,mode):
    if mode=='Full screen':win.showFullScreen()
    elif mode=='Maximized':win.showMaximized()
    else:win.showNormal()

def install(win):
    for shortcut in getattr(win,'bindings',[]):
        shortcut.setEnabled(False)
        shortcut.deleteLater()
    win.bindings=[]
    if not win.account:return
    def toggle():
        screen(win,'Windowed' if win.isFullScreen() else 'Full screen')
    def go(name):
        if name=='Help':win.help_button.click()
        elif name=='Full screen':toggle()
        else:win.goto(next(i for i,b in enumerate(win.buttons) if b.text()==('Request Console' if name=='New request' else name)))
    for name,key in win.prefs['keys'].items():
        sc=QShortcut(QKeySequence(key),win)
        sc.activated.connect(lambda n=name:go(n))
        win.bindings.append(sc)
    win.help_button.setText('Help  ·  '+win.prefs['keys']['Help'])
    win.new_request.setToolTip(win.prefs['keys']['New request'])
    win.profile_name.setText(win.profile_name.fontMetrics().elidedText(win.prefs["name"],Qt.ElideRight,165))
    win.profile_name.setToolTip(win.prefs['name'])

def build(win,box,label,button):
    page=box()
    prefs=win.prefs
    identity=box(True)
    identity.add(label('Account',18,bold=True))
    identity.add(label(f'{win.account.role}    /    {win.account.user_id}    /    Local account',14,'#a4b1cc'))
    row=box(horizontal=True)
    row.add(label('Display name',14))
    win.display_name=QLineEdit(prefs['name'])
    win.display_name.setMaxLength(25)
    row.add(win.display_name,1)
    identity.add(row)
    page.add(identity)
    display=box(True)
    display.add(label('Appearance',18,bold=True))
    win.theme_choice=Choices(['Dark','Light'],['Dark mode','Light mode'])
    win.mode_choice=Choices(['Windowed','Maximized','Full screen'])
    win.theme_choice.setCurrentText(prefs['theme'])
    win.mode_choice.setCurrentText(prefs['mode'])
    row=box(horizontal=True)
    row.add(win.theme_choice,2)
    row.add(win.mode_choice,3)
    display.add(row)
    page.add(display)
    keys=box(True)
    heading=box(horizontal=True)
    heading.add(label('Keyboard shortcuts',18,bold=True))
    heading.space()
    win.editors={}
    def reset():
        for k,editor in win.editors.items():editor.setCurrentText(DEFAULT[k])
    heading.add(button('Reset shortcuts',reset,'flat'))
    keys.add(heading)
    from picker import Picker
    grid=QGridLayout()
    grid.setHorizontalSpacing(14)
    grid.setVerticalSpacing(8)
    for i,key in enumerate(DEFAULT):
        values=PRESETS[key].copy()
        previous=prefs['keys'][key]
        if previous not in values:values[-1]=previous
        editor=Picker(values)
        editor.setCurrentText(previous)
        editor.setToolTip('Choose one of six shortcuts for '+key)
        win.editors[key]=editor
        grid.addWidget(label(key,14),i//2,(i%2)*2)
        grid.addWidget(editor,i//2,(i%2)*2+1)
    keys.layout().addLayout(grid)
    page.add(keys)
    footer=box(horizontal=True)
    note=label('Changes apply to this account only.',14,'#a4b1cc')
    note.setWordWrap(True)
    win.pref_note=note
    footer.add(note,1)
    def save():
        values={}
        for name,editor in win.editors.items():
            value=editor.currentText()
            if not re.match(r'^(Ctrl\+|Alt\+|Shift\+F|F[1-9])',value) or value in ['Alt+F4','Ctrl+C','Ctrl+V','Ctrl+X','Ctrl+A','Ctrl+Z','Ctrl+Y']:
                note.setText('Use Ctrl, Alt or a function key. Avoid standard editing shortcuts.')
                return
            if value in values.values():
                note.setText('Shortcut already assigned: '+value)
                return
            values[name]=value
        data=dict(name=win.display_name.text().strip() or win.account.role,theme=win.theme_choice.currentText(),mode=win.mode_choice.currentText(),keys=values)
        file=QSaveFile(str(win.pref_path))
        raw=json.dumps(data).encode()
        if not file.open(QIODevice.WriteOnly) or file.write(raw)!=len(raw) or not file.commit():
            note.setText('Could not save local preferences.')
            return
        win.prefs=data
        install(win)
        theme(win,data['theme'])
        screen(win,data['mode'])
        note.setText('Saved for '+win.account.user_id)
    win.save_settings=button('Save changes',save)
    footer.add(win.save_settings)
    page.add(footer)
    page.space()
    return page
