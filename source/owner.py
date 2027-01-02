"""Local desktop control panel. No services or network operations."""
import tkinter as tk
from tkinter import ttk, messagebox, filedialog, simpledialog
from tkinter.scrolledtext import ScrolledText
import json
from dispatch import Batch
from workforce import PROJECTS, overview
from operations import capacity
from control import Desk, CLIENTS, DEPTS, COMPANY

def main():
    root=tk.Tk()
    root.title('APEX AEGIS   /   Owner control center')
    root.withdraw()
    create=messagebox.askyesno('Owner','Create a new lab? Choose No to open a saved lab or backup.')
    path=(filedialog.asksaveasfilename if create else filedialog.askopenfilename)(defaultextension='.sqlite')
    if not path: return
    pw=simpledialog.askstring('Owner','Local passphrase (12+ characters for a new lab)',show='*')
    if not pw: return
    if create and pw!=simpledialog.askstring('Confirm','Repeat passphrase',show='*'): return
    try: desk=Desk(path,pw,create)
    except Exception:
        messagebox.showerror('Locked','Check passphrase, unused filename, database and permissions.')
        return
    del pw
    root.deiconify()
    root.geometry('1050x690')
    batch=None
    notice=tk.StringVar(value='No worker running')
    header=tk.Label(root,bg='#102b40',fg='white',font=('Segoe UI',13,'bold'),pady=12)
    header.pack(fill='x')
    left=ttk.Frame(root,padding=10)
    left.pack(side='left',fill='y')
    def field(name,items):
        ttk.Label(left,text=name).pack(anchor='w')
        b=ttk.Combobox(left,values=items,state='readonly',width=39)
        b.pack(fill='x',pady=3)
        if items:b.current(0)
        return b
    company=field('Company',[])
    client=field('Fictional client',list(CLIENTS))
    dept=field('Department and specialist',[k+' '+v[0] for k,v in DEPTS.items()])
    job=field('Task',[])
    output=ScrolledText(root,wrap='word',font=('Consolas',10),bg='#eef6f6',padx=16,pady=14)
    output.pack(fill='both',expand=True)
    def refresh(event=None):
        s=desk.view()
        header.config(text='Saurabh   /   '+desk.mode.upper()+'   |   '+('STOPPED' if s['halt'] else 'Fictional records only')+'   |   '+notice.get())
        def choices(b,values):
            b.config(values=values)
            if b.get() not in values:b.set(values[0] if values else '')
        choices(company,list(s['companies']))
        c=s['companies'].get(company.get(),{})
        d=dept.get()[:3]
        rows={k:j for k,j in s['jobs'].items() if (j['company'],j['client'],j['dept'])==
              (company.get(),client.get(),d)}
        choices(job,list(rows))
        w=c.get('team',{}).get(client.get()+'/'+d)
        info={'executive':overview(s,company.get(),client.get()),
              'stages':{k:[j['dept'],j['status'],j['depends']] for k,j in s['jobs'].items()
                        if j['client']==client.get() and j['company']==company.get()},
              'company':{k:v for k,v in c.items() if k!='team'},'worker':w,
              'tasks':{k:v['status'] for k,v in rows.items()},'selected':rows.get(job.get()),
              'incoming':[j['offer'] for j in s['jobs'].values() if w and
                          j.get('offer',{}).get('recipient')==w['id']],
              'resources':capacity(desk.path.parent),
              'recent owner audit':[e['data'] for e in s['audit'][-6:]][::-1]}
        output.config(state='normal')
        output.delete('1.0','end')
        output.insert('end','OWNER  /  AEGIS  /  EXECUTIVE  /  '+d+'\n'+DEPTS[d][1]+'\n'+DEPTS[d][2]+'\n\n'+json.dumps(info,indent=2,ensure_ascii=False))
        output.config(state='disabled')
    for b in (company,client,dept,job): b.bind('<<ComboboxSelected>>',refresh)
    def tick(active):
        nonlocal batch
        if batch is not active:return
        try:
            if active.tick():
                notice.set('Processing '+active.key+' / '+str(len(active.finished))+' drafted')
                header.config(text=notice.get())
                root.after(200,lambda:tick(active))
                return
            notice.set(str(len(active.finished))+' drafts awaiting QA')
        except Exception as exc:
            notice.set('Paused. Review the queue.')
            messagebox.showerror('Batch stopped',str(exc))
        finally:
            if active.proc is None and (active.cancelled or not active.todo):
                batch=None
                refresh()

    def run(a):
        nonlocal batch
        try:
            if a=='stop' and batch:
                batch.close()
                batch=None
                notice.set('Worker stopped')
            if a=='project':
                title=project.get()
                if messagebox.askyesno('Draft project',title+' / '+client.get()+' / '+', '.join(PROJECTS[title])+'?'):
                    desk.apply('project',company.get(),client.get(),name=title)
                    refresh()
                return
            if a in ('batch','gguf'):
                if batch: raise ValueError('Batch already running')
                model=None
                if a=='gguf':
                    path=filedialog.askopenfilename(filetypes=[('Trusted local GGUF','*.gguf')])
                    if not path:return
                    pin=simpledialog.askstring('Model verification','Trusted SHA256 from model publisher')
                    if not pin:return
                    model=dict(path=path,sha256=pin.strip().lower())
                active=Batch(desk,company.get(),client.get(),model)
                if messagebox.askyesno('Authorize draft batch',
                    f'{company.get()} / {client.get()} / {a}: {active.todo}. Drafts only, no release.'):
                    batch=active
                    tick(active)
                return
            if a=='backup':
                p=filedialog.asksaveasfilename(defaultextension='.sqlite')
                if p:desk.backup(p)
                return
            if a=='export':
                j=desk.view()['jobs'][job.get()]
                if j['status']!='released':raise ValueError('Release required')
                p=filedialog.asksaveasfilename(defaultextension='.json')
                if p:
                    with open(p,'x',encoding='utf8') as f:json.dump(j,f,indent=2)
                return
            if a=='next draft':
                k=desk.next_draft(company.get(),client.get())
                dept.set(next(x for x in dept['values'] if x.startswith(desk.view()['jobs'][k]['dept'])))
                job.set(k)
                refresh()
                return
            if a in ('share summary','withdraw'):
                target=simpledialog.askstring('Local summary only','Destination department ID, e.g. D11')
                if not target:return
                if not messagebox.askyesno('Owner decision',f'{a} {job.get()} / {client.get()} to {target}?'):return
                desk.apply(a,job.get(),client.get(),target.strip().upper())
                refresh()
                return
            args={}
            if a=='company':
                name=simpledialog.askstring('Company','Company name',initialvalue=COMPANY)
                if not name:return
                args['name']=name
            if a=='plan':
                dep=simpledialog.askstring('Plan','Required earlier task ID, or leave blank')
                if dep is None:return
                args['depends']=dep.strip()
            key=job.get() if a in ('authorize','draft','classify','qa','security','release','cancel') else company.get()
            if a in ('authorize','release','approve company','resume','revoke','retire'):
                if not messagebox.askyesno('Owner decision',f'{a} {key} / {client.get()} / {dept.get()}?'):return
            result=desk.apply(a,key,client.get(),dept.get()[:3],**args)
            if a=='company':company.set(result)
            if a=='plan':job.set(result)
            refresh()
        except Exception as e:
            messagebox.showerror('Not completed',str(e))
    project=field('Project template',list(PROJECTS))
    for row in ('project|batch|gguf','company|approve company','team|resume|plan','simulation|authorize','draft|qa|security','next draft|classify','share summary|withdraw','release|export|backup','suspend|revoke|retire','cancel|stop'):
        bar=ttk.Frame(left)
        bar.pack(fill='x',pady=3)
        for act in row.split('|'):
            tk.Button(bar,text={'stop':'STOP ALL','resume':'Approve role','draft':'Mock draft','authorize':'Approve 5 min'}.get(act,act.title()),
                bg='#aa3232' if act=='stop' else '#12665e',fg='white',pady=5,
                command=lambda a=act:run(a)).pack(side='left',expand=True,fill='x',padx=1)
    refresh()
    try:root.mainloop()
    finally:
        if batch:batch.close()
        desk.close()

if __name__=='__main__':main()

