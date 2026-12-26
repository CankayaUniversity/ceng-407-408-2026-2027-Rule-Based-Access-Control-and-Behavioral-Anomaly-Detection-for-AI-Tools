from pathlib import Path
from PySide6.QtWidgets import QFileDialog,QListWidget,QDialog,QVBoxLayout
from access import read_policy,POLICY
import appearance

def build(win,box,label,button):
    p=box(True)
    p.setFixedWidth(300)
    p.pending={}
    baseline={}
    p.add(label("Pending rules",17,bold=True))
    hint=label("Review before applying. Only listed tools will change.",13)
    hint.setWordWrap(True)
    p.add(hint)
    listing=QListWidget()
    def render():
        listing.clear()
        for name,v in p.pending.items():
            listing.addItem(f"{name}\n{baseline.get(name,'Default DENY')} -> {v}")
        p.apply_button.setEnabled(bool(p.pending))
        win.preview_button.setText(f"Pending rules ({len(p.pending)})")
    def stage(data):
        current=read_policy(POLICY)
        if p.pending and baseline!=current:raise ValueError("Clear the preview and reload.")
        baseline.clear()
        baseline.update(current)
        p.pending.update(data)
        render()
        win.notify("Rules staged","Review before applying.")
    def load(path):
        try:stage(read_policy(Path(path),True))
        except (ValueError,OSError) as e:win.notify("Import failed",str(e),"error")
    def choose():
        file,_=QFileDialog.getOpenFileName(win,"Load rules","","JSON (*.json)")
        if file:load(file)
    def selected():
        try:stage({win.target.currentText():win.permission.currentText()})
        except (ValueError,OSError) as e:win.notify("Cannot stage",str(e),"error")
    def clear():
        p.pending.clear()
        render()
    def discard():
        if listing.currentRow()>=0:
            del p.pending[list(p.pending)[listing.currentRow()]]
            render()
    def apply():
        try:win.account.apply_changes(p.pending,baseline)
        except (ValueError,OSError) as e:
            win.notify("Update failed",str(e),"error")
            return
        clear()
        win.refresh_rules()
        win.notify("Permissions updated","Changes saved.","success")
    for pair in [(("Load JSON",choose),("Stage rule",selected)),(("Discard",discard),("Clear all",clear))]:
        row=box(horizontal=True)
        for text,fn in pair:row.add(button(text,fn,"flat"))
        p.add(row)
        if pair[0][0]=="Load JSON":p.add(listing,1)
    p.apply_button=button("Apply changes",apply)
    p.add(p.apply_button)
    p.load_file=load
    render()
    return p

def confirm_delete(win,name,label,button):
    d=QDialog(win)
    d.setWindowTitle("Delete tool")
    layout=QVBoxLayout(d)
    note=label(f"Delete {name} and its rule permanently? Logs will be retained.")
    layout.addWidget(note)
    def remove():
        try:win.delete_custom(name)
        except (OSError,ValueError) as e:
            note.setText(str(e))
            return
        d.accept()
    layout.addWidget(button("Cancel",d.reject,"flat"))
    layout.addWidget(button("Delete tool",remove))
    appearance.restyle(d)
    d.open()
    appearance.caption(d)
