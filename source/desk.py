"""Offline APEX Community Edition dashboard."""
import json, sys
from pathlib import Path
import tkinter as tk
from tkinter import messagebox, filedialog
HERE=Path(__file__).resolve().parent
sys.path.insert(0,str(HERE))
import binary_review
from engine import CLIENTS, RULES, Lab, Denied

def fixture():
    data=(HERE.parent/"tests"/"pilot.json").read_text(encoding="utf-8-sig")
    events=json.loads(data)["events"]
    if events != [{"tenant":"store-a","id":"1","kind":"backup_failed"}]*2 + [
            {"tenant":"gym-b","id":"1","kind":"access_changed"}]:
        raise Denied("Only the bundled demo is supported")
    return events

def report_text(lab,t):
    rows=lab.report(t,lab.spaces[t].staff['Reporter'])
    lines=["APEX  /  Synthetic security review",CLIENTS[t]+"  |  "+t,
           "Fictional records only. No action executed.",""]
    for key,kind,state in rows:
        role,title,action=RULES[kind]
        lines.extend([f"{title}  |  {role}  |  {state}",f"Local reference {key}",action,""])
    return "\n".join(lines)

BG='#0b1524'; PANEL='#15263b'; WHITE='#edf5ff'; MINT='#70e4c4'; SOFT='#b8cbe0'; RED='#ffaba4'; AMBER='#ffd28a'

class Desk:
    def __init__(self,root):
        self.root=root
        self.lab=Lab()
        self.clear_review()
        self.tenant='store-a'
        self.page='Findings'
        root.title('APEX   /   Community Edition    •    Offline lab')
        root.configure(bg=BG)
        root.geometry('1010x640')
        root.minsize(850,535)
        top=tk.Frame(root,bg=BG)
        top.pack(fill='x',padx=22,pady=16)
        self.label(top,'A P E X    /    Security desk',WHITE,17).pack(side='left')
        self.button(top,'Emergency stop',self.stop,RED).pack(side='right')
        self.startbtn=self.button(top,'Start simulation',self.start,MINT)
        self.startbtn.pack(side='right',padx=10)
        self.state=self.label(top,'',MINT)
        self.state.pack(side='right')
        self.label(root,'COMMUNITY   /   FICTIONAL CLIENTS     •     Local rules     •     No system actions     •     Session resets on exit',SOFT,10).pack(anchor='w',padx=22)
        frame=tk.Frame(root,bg=BG)
        frame.pack(fill='both',expand=True,padx=22,pady=15)
        self.nav=tk.Frame(frame,bg=PANEL)
        self.nav.pack(side='left',fill='y')
        self.main=tk.Frame(frame,bg=BG)
        self.main.pack(side='right',fill='both',expand=True,padx=(16,0))
        self.draw()

    def label(self,parent,text,color=WHITE,size=11):
        return tk.Label(parent,text=text,bg=parent['bg'],fg=color,anchor='w',justify='left',
                        font=('Segoe UI',size,'bold' if size>=14 else 'normal'))
    def button(self,p,text,fn,color=SOFT):
        def invoke():
            try: fn()
            except (Denied,ValueError,OSError) as exc:
                messagebox.showwarning('APEX • Action blocked',str(exc),parent=self.root)
            self.draw()
        return tk.Button(p,text=text,command=invoke,relief='flat',cursor='hand2',font=('Segoe UI',10,'bold'),
                         bg=color,fg=BG,padx=12,pady=7)
    def start(self):
        self.lab.start()
        try: self.lab.simulate(fixture())
        except Exception:
            self.lab.stop()
            raise
    def select(self,t):
        self.clear_review()
        self.tenant=t
        self.page='Findings'
    def export(self):
        text=report_text(self.lab,self.tenant)
        path=filedialog.asksaveasfilename(parent=self.root,initialfile=self.tenant+'-review.txt',
                                         defaultextension='.txt',filetypes=[('Text','*.txt')])
        if path:
            if Path(path).suffix.lower()!='.txt' or Path(path).exists():
                raise Denied('Choose a new .txt filename.')
            with open(path,'x',encoding='utf-8') as out: out.write(text)
    def toggle(self,r):
        t=self.tenant
        w=self.lab.spaces[t].staff[r]
        self.lab.lifecycle(t,r,'suspended' if w.status=='active' else 'active')
    def stop(self):
        self.clear_review()
        self.lab.stop()

    def clear_review(self):
        self.reference=None
        self.analysis='Choose a sample or select your own Windows build.\nNo file has been read yet.'

    def analyze(self,mode):
        if self.lab.stopped or self.page!='Reverse' or mode not in ('Sample','Open','Compare'):
            raise Denied('Start simulation and open Reverse engineering first.')
        if mode=='Compare' and self.reference is None:
            raise Denied('Open the first build before comparing.')
        prior=self.reference if mode=='Compare' else None
        if mode=='Sample':
            data=binary_review.sample()
            title='Synthetic example'
        else:
            path=filedialog.askopenfilename(parent=self.root,title='Select an authorized local EXE or DLL',
                                          filetypes=[('Windows PE','*.exe *.dll')])
            if not path:return
            self.analysis='File could not be analyzed.'
            if mode=='Open':self.reference=None
            data=binary_review.read_local(path)
            title='Selected file' if not prior else 'Second file'
        result=binary_review.inspect(data)
        self.analysis=title+'\n'+binary_review.describe(result,prior)
        if not prior:self.reference=result

    def reverse_panel(self):
        self.label(self.main,'Reverse engineering',WHITE,16).pack(anchor='w')
        self.label(self.main,'Operator only   /   Read-only   /   No client records',MINT,10).pack(anchor='w')
        self.label(self.main,'Use only your own or authorized local EXE and DLL files, up to 16 MiB.',SOFT,10).pack(anchor='w',pady=6)
        if self.lab.stopped:
            self.label(self.main,'Click Start simulation to enable the viewer.',AMBER).pack(anchor='w',pady=12)
            return
        bar=tk.Frame(self.main,bg=BG)
        bar.pack(fill='x',pady=6)
        for mode,title in [('Sample','Try sample'),('Open','Open file'),('Compare','Compare'),('Clear','Clear')]:
            fn=self.clear_review if mode=='Clear' else lambda x=mode:self.analyze(x)
            btn=self.button(bar,title,fn,MINT if mode=='Open' else SOFT)
            btn.pack(side='left',padx=(0,6))
            if mode=='Compare' and self.reference is None:btn.configure(state='disabled')
        pane=tk.Frame(self.main,bg=PANEL)
        pane.pack(fill='both',expand=True,pady=6)
        scroll=tk.Scrollbar(pane)
        scroll.pack(side='right',fill='y')
        view=tk.Text(pane,bg=PANEL,fg=WHITE,font=('Consolas',10),height=8,width=40,wrap='char',
                     padx=12,pady=10,relief='flat',yscrollcommand=scroll.set)
        scroll.configure(command=view.yview)
        view.pack(fill='both',expand=True)
        view.insert('1.0',self.analysis)
        view.configure(state='disabled')

    def draw(self):
        for panel in (self.nav,self.main):
            for child in panel.winfo_children(): child.destroy()
        stopped=self.lab.stopped
        self.startbtn.configure(state='normal' if stopped else 'disabled')
        self.state.configure(text='PAUSED' if stopped else 'RUNNING',fg=AMBER if stopped else MINT)
        self.label(self.nav,'   CLIENTS',SOFT,10).pack(anchor='w',pady=14)
        for t,name in CLIENTS.items():
            self.button(self.nav,name,lambda x=t:self.select(x),MINT if t==self.tenant and self.page!='Reverse' else SOFT).pack(fill='x',padx=12,pady=5)
        self.label(self.nav,'   CENTRAL MANAGER',SOFT,10).pack(anchor='w',pady=(26,4))
        self.button(self.nav,'Reverse engineering',lambda:setattr(self,'page','Reverse'),
                    MINT if self.page=='Reverse' else SOFT).pack(fill='x',padx=12,pady=8)
        if self.page=='Reverse':
            self.reverse_panel()
            return
        count=sum(len(s.findings) for s in self.lab.spaces.values())
        pending=sum(list(s.reviews.values()).count('pending') for s in self.lab.spaces.values())
        self.label(self.nav,f'   {count} findings\n   {pending} pending reviews',WHITE).pack(anchor='w',pady=6)
        t=self.tenant
        s=self.lab.spaces[t]
        self.label(self.main,CLIENTS[t]+'    /    '+t,WHITE,16).pack(anchor='w')
        self.label(self.main,f'Manager   {t}/Manager     •     {len(s.events)} unique events     •     {len(s.queue)} queued',SOFT,10).pack(anchor='w',pady=5)
        tabs=tk.Frame(self.main,bg=BG)
        tabs.pack(fill='x',pady=8)
        for page in ('Findings','Team','History'):
            self.button(tabs,page,lambda v=page:setattr(self,'page',v),MINT if page==self.page else SOFT).pack(side='left',padx=(0,7))
        if not stopped:
            self.button(tabs,'Save report',self.export).pack(side='right')
        body=tk.Frame(self.main,bg=PANEL)
        body.pack(fill='both',expand=True,pady=5)
        if self.page=='History':
            box=tk.Text(body,bg=PANEL,fg=SOFT,wrap='word',font=('Consolas',10),height=8,width=45,relief='flat',padx=12,pady=12)
            box.pack(fill='both',expand=True)
            box.insert('end','Audit chain   '+('consistent' if self.lab.intact(t) else 'MISMATCH')+'\n\n')
            for _,idx,stamp,actor,event,_,_ in reversed(s.audit):
                box.insert('end',f'{idx}   {stamp[11:19]} UTC   {actor}\n{event}\n\n')
            box.configure(state='disabled')
        elif stopped:
            self.label(body,'Simulation paused',AMBER,16).pack(anchor='w',padx=18,pady=16)
            self.label(body,'Start simulation dabayein.\n\nReview three fictional clients and check their reports.\nEmergency stop clears queued work. History stays visible.',SOFT).pack(anchor='w',padx=18)
        elif self.page=='Team':
            for r,w in s.staff.items():
                row=tk.Frame(body,bg=PANEL)
                row.pack(fill='x',padx=14,pady=5)
                self.label(row,w.uid+'   /   '+w.status,WHITE).pack(side='left')
                self.button(row,'Suspend' if w.status=='active' else 'Resume',lambda role=r:self.toggle(role),AMBER if w.status=='active' else MINT).pack(side='right')
        elif s.staff["Manager"].status!="active":
            self.label(body,"Manager suspended. Resume from Team.",AMBER).pack(pady=20)
        else:
            for key,kind in s.findings.items():
                role,title,advice=RULES[kind]
                self.label(body,title,AMBER,17).pack(anchor='w',padx=18,pady=14)
                self.label(body,f'{role}   /   {key}   /   {s.reviews[key].upper()}',MINT).pack(anchor='w',padx=18)
                note=self.label(body,advice,WHITE)
                note.configure(wraplength=510)
                note.pack(anchor='w',padx=18,pady=12)
                if s.reviews[key]=='pending':
                    row=tk.Frame(body,bg=PANEL)
                    row.pack(fill='x',padx=18)
                    for choice,title in [('acknowledged','Acknowledge'),('escalated','Flag for review')]:
                        self.button(row,title,lambda k=key,c=choice:self.lab.review(t,k,c)).pack(side='left',padx=(0,8))
                self.label(body,'Practice decision only. No message is sent.',SOFT,10).pack(anchor='w',padx=18,pady=9)

if __name__=='__main__':
    window=tk.Tk()
    Desk(window)
    window.mainloop()



