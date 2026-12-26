from PySide6.QtWidgets import QComboBox,QFrame,QVBoxLayout,QLineEdit,QListWidget,QDialog,QLabel
from PySide6.QtCore import Qt,QPoint
from catalog import TOOLS,KINDS,register

from PySide6.QtWidgets import QApplication,QPushButton,QHBoxLayout
from PySide6.QtCore import QEvent,QTimer
from PySide6.QtGui import QPainter,QPen,QColor
import appearance

class Options(QFrame):
    def __init__(self,owner):
        super().__init__(owner,Qt.Popup|Qt.FramelessWindowHint)
        self.owner=owner
        self.setAttribute(Qt.WA_DeleteOnClose)
        QApplication.instance().installEventFilter(self)

    def eventFilter(self,obj,e):
        if not self.isVisible():return False
        if e.type()==QEvent.KeyPress:
            if e.key()==Qt.Key_Escape:
                self.close()
                return True
            if e.key() in (Qt.Key_Up,Qt.Key_Down):
                items=self.findChild(QListWidget)
                items.setCurrentRow(max(0,min(items.count()-1,items.currentRow()+(1 if e.key()==Qt.Key_Down else -1))))
                return True
            if e.key() in (Qt.Key_Enter,Qt.Key_Return):
                self.choose()
                return True
        if e.type()==QEvent.MouseButtonPress and not self.rect().contains(self.mapFromGlobal(e.globalPosition().toPoint())):
            self.setAttribute(Qt.WA_NoMouseReplay)
            self.close()
            return True
        return False

    def hideEvent(self,e):
        QApplication.instance().removeEventFilter(self)
        self.owner.popup=None
        self.owner.update()
        super().hideEvent(e)

class Picker(QComboBox):
    popup=None
    def mousePressEvent(self,e):
        if e.button()==Qt.LeftButton:
            self.setFocus()
            self.showPopup()
            e.accept()
    def keyPressEvent(self,e):
        if e.key() in (Qt.Key_Return,Qt.Key_Enter,Qt.Key_Space,Qt.Key_Down,Qt.Key_Up):
            self.showPopup()
        else:super().keyPressEvent(e)
    def hidePopup(self):
        if self.popup:self.popup.close()
        super().hidePopup()
    def paintEvent(self,e):
        super().paintEvent(e)
        p=QPainter(self)
        p.setRenderHint(QPainter.Antialiasing)
        p.setPen(QPen(QColor(appearance.color('#b29aff')),2,Qt.SolidLine,Qt.RoundCap))
        x,y=self.width()-20,self.height()//2
        dy=2 if self.popup is None else -2
        p.drawLine(x-5,y-dy,x,y+dy)
        p.drawLine(x,y+dy,x+5,y-dy)
        p.end()

    def __init__(self,items):
        super().__init__()
        self.addItems(list(items))
        self.setMinimumWidth(150)
        self.setSizeAdjustPolicy(QComboBox.AdjustToMinimumContentsLengthWithIcon)
        self.setMaxVisibleItems(7)
        self.setToolTip('Open list and type to filter')
    def showPopup(self):
        if self.popup:return
        popup=Options(self)
        self.popup=popup
        popup.setAttribute(Qt.WA_DeleteOnClose)
        popup.setObjectName('choicesPopup')
        popup.setStyleSheet("""
        QFrame#choicesPopup{background:#141f38;border:1px solid #625690;border-radius:10px}
        QListWidget{background:#141f38;border:0;outline:none}
        QListWidget::item{padding:8px 12px;color:#dbe3f8;border-radius:5px}
        QListWidget::item:selected{background:#473875;color:white}
        QListWidget::item:hover{background:#2b3655}
        """)
        layout=QVBoxLayout(popup)
        find=QLineEdit()
        find.setPlaceholderText('Search options…')
        find.setClearButtonEnabled(True)
        head=QHBoxLayout()
        head.addWidget(find,1)
        close=QPushButton("Close")
        close.setObjectName("flat")
        close.clicked.connect(popup.close)
        head.addWidget(close)
        layout.addLayout(head)
        options=QListWidget()
        layout.addWidget(options)
        def search(text):
            options.clear()
            options.addItems([self.itemText(i) for i in range(self.count()) if text.strip().casefold() in self.itemText(i).casefold()])
            if options.count():
                options.setCurrentRow(0 if text else self.currentIndex())
            else:
                options.addItem('No matches')
                options.item(0).setFlags(Qt.NoItemFlags)
        def choose(*_):
            item=options.currentItem()
            if item and self.findText(item.text())>=0:
                self.setCurrentText(item.text())
                popup.close()
        popup.choose=choose
        search('')
        find.textChanged.connect(search)
        find.returnPressed.connect(choose)
        options.itemClicked.connect(choose)
        options.itemActivated.connect(choose)
        bounds=self.screen().availableGeometry()
        pos=self.mapToGlobal(QPoint(0,self.height()+4))
        width=max(260,self.width())
        height=min(340,82+38*self.count())
        y=pos.y() if pos.y()+height<=bounds.bottom() else pos.y()-self.height()-height-8
        popup.setGeometry(min(pos.x(),bounds.right()-width),max(bounds.top(),y),width,height)
        appearance.restyle(popup)
        popup.show()
        find.setFocus()

def guide(dialog,layout,label,button,title,body):
    header=QHBoxLayout()
    header.addWidget(label(title,20,bold=True),1)
    note=label(body,14,'#c2cee5')
    note.setWordWrap(True)
    note.setStyleSheet('background:#202c45;color:#c2cee5;padding:12px;border-radius:8px')
    note.hide()
    def toggle():
        note.setVisible(note.isHidden())
        help_btn.setText("Hide help" if not note.isHidden() else "Help · F1")
        dialog.adjustSize()
    help_btn=button("Help · F1",toggle,"flat")
    help_btn.setShortcut("F1")
    help_btn.setAutoDefault(False)
    header.addWidget(help_btn)
    layout.addLayout(header)
    layout.addWidget(note)

def new_tool(win,label,button):
    if not win.admin:return
    if win.worker and win.worker.isRunning():
        win.notice.setText('Wait for the current request to finish.')
        return
    dialog=QDialog(win)
    dialog.setWindowTitle('Add tool')
    dialog.setMinimumWidth(465)
    layout=QVBoxLayout(dialog)
    layout.setContentsMargins(22,22,22,22)
    layout.setSpacing(12)
    guide(dialog,layout,label,button,'New MCP tool','Name the tool using 2–32 lowercase letters, numbers or underscores. Start with a letter. Choose Word count, Character count or Uppercase. Press Esc to close the list. Continue to set permissions.')
    layout.addWidget(label('Tool name'))
    name=QLineEdit()
    name.setPlaceholderText('e.g. count_words')
    layout.addWidget(name)
    layout.addWidget(label('Operation'))
    kind=Picker(KINDS)
    layout.addWidget(kind)
    action=Picker(["Default DENY","DENY","ALLOW"])
    layout.addWidget(action)
    msg=label('Text input only, up to 1,024 bytes. Access starts denied. Adding a tool starts a new MCP session on the next call.',14,'#becbe8')
    msg.setWordWrap(True)
    layout.addWidget(msg)
    def submit():
        try:
            win.add_tool(name.text().strip(),kind.currentText())
        except (ValueError,OSError) as exc:
            msg.setText(str(exc))
            return
        tool=name.text().strip()
        if action.currentIndex():
            try:win.account.update(tool,action.currentText())
            except (OSError,ValueError) as e:
                win.notify("Rule not saved",str(e),"error")
                dialog.accept()
                return
            win.refresh_rules()
        win.notify("Tool created",tool,"success")
        dialog.accept()
    layout.addWidget(button("Create tool",submit))
    layout.addWidget(button('Cancel',dialog.reject,'flat'))
    dialog.setAttribute(Qt.WA_DeleteOnClose)
    appearance.restyle(dialog)
    dialog.open()
    appearance.caption(dialog)

def rule_editor(win,label,button):
    if not win.admin:return
    from engine import rules
    dialog=QDialog(win)
    dialog.setWindowTitle('Access rule')
    dialog.setMinimumWidth(450)
    layout=QVBoxLayout(dialog)
    layout.setContentsMargins(24,24,24,24)
    layout.setSpacing(13)
    guide(dialog,layout,label,button,'Configure access','Choose a tool and one global rule. ALLOW permits valid inputs, DENY blocks access and REMOVE restores default denial. Cancel keeps the previous rule.')
    layout.addWidget(label('Tool'))
    target=Picker(TOOLS)
    target.setCurrentText(win.target.currentText())
    layout.addWidget(target)
    layout.addWidget(label('Permission'))
    action=Picker(['DENY','ALLOW','REMOVE'])
    layout.addWidget(action)
    note=label('',14,'#bfccec')
    note.setWordWrap(True)
    layout.addWidget(note)
    def explain():
        note.setText({'ALLOW':'Allow valid requests for all local accounts. Parameter checks still apply.','DENY':'Block this tool for all accounts before execution.','REMOVE':'Delete the rule. The tool stays registered and access returns to default denial.'}[action.currentText()])
    def save():
        try:
            win.account.update(target.currentText(),action.currentText())
        except (OSError,PermissionError) as exc:
            note.setText(str(exc))
            return
        win.target.setCurrentText(target.currentText())
        win.refresh_rules()
        win.notice.setText(target.currentText()+'   /   '+rules().get(target.currentText(),'Default DENY')+'   /   Saved')
        dialog.accept()
    submit=button('Save rule',save)
    layout.addWidget(submit)
    layout.addWidget(button('Cancel',dialog.reject,'flat'))
    def select():
        current=rules().get(target.currentText())
        action.setCurrentText(current or 'DENY')
        submit.setText('Update rule' if current else 'Add rule')
        explain()
    target.currentTextChanged.connect(select)
    action.currentTextChanged.connect(explain)
    select()
    dialog.setAttribute(Qt.WA_DeleteOnClose)
    appearance.restyle(dialog)
    dialog.open()
    appearance.caption(dialog)
