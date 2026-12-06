#!/usr/bin/env python3
"""Turk Live Lite — single-file Linux IPTV browser; Python 3, Tk, SQLite, MPV."""
import os, re, sqlite3, subprocess, threading, queue, urllib.request, urllib.parse, tkinter as tk
from tkinter import ttk, messagebox, simpledialog
from pathlib import Path
import ctypes, json, socket, unicodedata, sys, shutil, hashlib
from functools import lru_cache

# Change the appearance here without rebuilding the application.
NAME='Turk Live Lite | تورك لايف'
BG='#101722'; PANEL='#1b2939'; FG='#f2f6ff'; ACCENT='#327fa8'; MUTED='#a8bed1'
PAGE=100
VERSION='1.2'
UPDATE_URL='https://turknet.live/lite.py'
# Explicit Arabic shaping for legacy Tk, independent of external libraries.
_forms={}
for _cp in range(0xFB50,0xFF00):
    _d=unicodedata.decomposition(chr(_cp)).split()
    if len(_d)==2 and _d[0] in ('<isolated>','<initial>','<medial>','<final>'):
        _forms.setdefault(chr(int(_d[1],16)),{})[_d[0][1:-1]]=chr(_cp)
def _shape(s):
    out=[]
    for i,ch in enumerate(s):
        f=_forms.get(ch,{})
        if not f: out.append(ch); continue
        p=i-1; n=i+1
        while p>=0 and unicodedata.category(s[p])=='Mn': p-=1
        while n<len(s) and unicodedata.category(s[n])=='Mn': n+=1
        pf=_forms.get(s[p],{}) if p>=0 else {}
        nf=_forms.get(s[n],{}) if n<len(s) else {}
        prev=bool('initial' in pf and 'final' in f)
        nxt=bool('initial' in f and 'final' in nf)
        out.append(f.get('medial' if prev and nxt else 'final' if prev else 'initial' if nxt else 'isolated',ch))
    return ''.join(out)
try:
    _fb=ctypes.CDLL('libfribidi.so.0')
    _fb.fribidi_get_bidi_type.argtypes=[ctypes.c_uint32]
    _fb.fribidi_get_bidi_type.restype=ctypes.c_uint32
    _fb.fribidi_log2vis.argtypes=[ctypes.POINTER(ctypes.c_uint32),ctypes.c_int,ctypes.POINTER(ctypes.c_uint32),ctypes.POINTER(ctypes.c_uint32),ctypes.c_void_p,ctypes.c_void_p,ctypes.c_void_p]
    _fb.fribidi_log2vis.restype=ctypes.c_uint8
except (OSError,AttributeError): _fb=None
@lru_cache(maxsize=4096)
def rtl(s):
    if not s or not any(unicodedata.bidirectional(ch) in ('AL','R') for ch in s): return s
    shaped=_shape(s)
    if _fb:
        n=len(shaped); a=(ctypes.c_uint32*n)(*map(ord,shaped)); b=(ctypes.c_uint32*n)()
        direction=ctypes.c_uint32(_fb.fribidi_get_bidi_type(ord(' ')))
        if _fb.fribidi_log2vis(a,n,ctypes.byref(direction),b,None,None,None):
            return ''.join(map(chr,b)).replace('\ufeff','')
    # Preserve Latin words and digits while reversing Arabic runs.
    return re.sub(r'[\u0590-\u08ff\ufb50-\ufdff\ufe70-\ufeff]+(?: +[\u0590-\u08ff\ufb50-\ufdff\ufe70-\ufeff]+)*',lambda m:m.group()[::-1],shaped)

BASE=Path.home()/'.local/share/turk-live-lite'; BASE.mkdir(parents=True,exist_ok=True)
os.chmod(BASE,0o700)
DB=BASE/'library.sqlite'; URL=BASE/'source.txt'
ATTR=re.compile(r'([\w-]+)="([^"]*)"')

def connect(path=DB):
    c=sqlite3.connect(path,timeout=10)
    c.execute('CREATE TABLE IF NOT EXISTS channels(id INTEGER PRIMARY KEY,name TEXT,grp TEXT,url TEXT,kind TEXT)')
    c.execute('CREATE TABLE IF NOT EXISTS favorites(url TEXT PRIMARY KEY)')
    c.execute('CREATE INDEX IF NOT EXISTS category_idx ON channels(kind,grp,id)')
    return c

def category(group,url):
    s=group.casefold(); p=urllib.parse.urlsplit(url).path.lower()
    if '/series/' in p or any(x in s for x in ('series','مسلسلات','dizi')): return 'المسلسلات'
    if '/movie/' in p or any(x in s for x in ('movies','vod','أفلام','افلام','film')): return 'الأفلام'
    return 'المباشر'

class App:
    def __init__(self,root):
        self.root=root; root.title('Turk Live Lite '+VERSION); root.geometry('1000x580'); root.minsize(640,400); root.configure(bg=BG)
        self.db=connect(); self.events=queue.Queue(); self.busy=False; self.player=None; self.offset=0; self.rows=[]; self.groups=[]; self.job=None; self.playing=None; self.full=False; self.external=False; self.ipc=BASE/('mpv-'+str(os.getpid())+'.sock'); self.keyfile=BASE/('keys-'+str(os.getpid())+'.txt'); self.keyfile.write_text(''); self.keypos=0; self.hidejob=None; self.updating=False; self.lua=BASE/('remote-'+str(os.getpid())+'.lua'); self.remote_script()
        style=ttk.Style(root); style.theme_use('clam'); style.configure('Treeview',background=PANEL,fieldbackground=PANEL,foreground=FG,rowheight=29,borderwidth=0); style.configure('Treeview.Heading',background=BG,foreground=FG); style.map('Treeview',background=[('selected',ACCENT)])
        top=tk.Frame(root,bg=BG); self.top=top; top.pack(fill='x',padx=12,pady=8)
        tk.Label(top,text=rtl(NAME),bg=BG,fg=FG,font=('Sans',18,'bold')).pack(side='right')
        self.button(top,'إضافة اشتراك',self.source).pack(side='left',padx=3); self.button(top,'تحديث القائمة',self.refresh).pack(side='left',padx=3); self.button(top,'الإعدادات',self.settings).pack(side='left',padx=3)
        nav=tk.Frame(root,bg=BG); self.nav=nav; nav.pack(fill='x',padx=12)
        self.kind=tk.StringVar(value='المباشر'); self.search=tk.StringVar()
        for k in ('المباشر','الأفلام','المسلسلات','المفضلة'):
            self.button(nav,k,lambda k=k:self.switch(k)).pack(side='right',padx=3)
        entry=tk.Entry(nav,textvariable=self.search,bg=PANEL,fg=FG,insertbackground=FG,relief='flat',font=('Sans',12)); entry.pack(side='left',fill='x',expand=True,ipady=6); self.search.trace_add('write',self.debounce)
        body=tk.PanedWindow(root,bg=BG,sashwidth=5); self.body=body; body.pack(fill='both',expand=True,padx=12,pady=9)
        left=tk.Frame(body,bg=PANEL); right=tk.Frame(body,bg=PANEL); body.add(left,width=175,minsize=100); body.add(right,width=290,minsize=150); self.left=left; self.right=right
        tk.Label(left,text=rtl('الفئات'),bg=PANEL,fg=MUTED).pack(fill='x',pady=5)
        self.groupbox=tk.Listbox(left,bg=PANEL,fg=FG,selectbackground=ACCENT,relief='flat',highlightthickness=0,exportselection=False); self.groupbox.pack(side='left',fill='both',expand=True); gs=ttk.Scrollbar(left,command=self.groupbox.yview); gs.pack(side='right',fill='y'); self.groupbox.configure(yscrollcommand=gs.set); self.groupbox.bind('<<ListboxSelect>>',lambda e:self.reset())
        self.tree=ttk.Treeview(right,columns=('name','group'),show='headings',selectmode='browse'); self.tree.heading('name',text=rtl('القناة / المحتوى')); self.tree.heading('group',text=rtl('الفئة')); self.tree.column('name',width=240,anchor='e'); self.tree.column('group',width=90,anchor='e'); self.tree.pack(side='left',fill='both',expand=True); ts=ttk.Scrollbar(right,command=self.tree.yview); ts.pack(side='right',fill='y'); self.tree.configure(yscrollcommand=ts.set); self.tree.bind('<Double-1>',lambda e:self.play()); self.tree.bind('<Return>',lambda e:self.play())
        video=tk.Frame(body,bg=BG); self.video=video; body.add(video,minsize=190)
        self.now=tk.StringVar(value='Turk Live Lite'); self.nowlabel=tk.Label(video,textvariable=self.now,bg=BG,fg=FG,wraplength=300); self.nowlabel.pack(fill='x',pady=3)
        self.screen=tk.Frame(video,bg='black',width=300,height=220); self.screen.pack(fill='both',expand=True)
        controls=tk.Frame(video,bg=BG); self.controls=controls; controls.pack(fill='x')
        for label,cmd in [('◀',lambda:self.zap(-1)),('▶',lambda:self.zap(1)),('⏯',lambda:self.send(['cycle','pause'])),('−',lambda:self.send(['add','volume',-5])),('+',lambda:self.send(['add','volume',5])),('⛶',self.fullscreen),('■',self.stop)]:
            self.button(controls,label,cmd).pack(side='left',expand=True,fill='x')
        self.modebutton=self.button(video,'نافذة مستقلة / مدمجة',self.toggle_external); self.modebutton.pack(fill='x')
        foot=tk.Frame(root,bg=BG); self.foot=foot; foot.pack(fill='x',padx=12,pady=(0,8)); self.status=tk.StringVar(value=rtl('جاهز')); tk.Label(foot,textvariable=self.status,bg=BG,fg=MUTED).pack(side='left');
        for label,cmd in [('تشغيل',self.play),('♡',self.favorite),('صفحة تالية',lambda:self.page(1)),('صفحة سابقة',lambda:self.page(-1))]: self.button(foot,label,cmd).pack(side='right',padx=3)
        self.loadgroups(); self.show(); root.after(150,self.poll); root.protocol('WM_DELETE_WINDOW',self.close); root.bind('<Escape>',lambda e:self.back()); root.bind('<Prior>',lambda e:self.zap(-1)); root.bind('<Next>',lambda e:self.zap(1)); root.bind('<Up>',lambda e:self.remote_key(e,'prev')); root.bind('<Down>',lambda e:self.remote_key(e,'next')); root.bind('<Left>',lambda e:self.remote_key(e,'minus')); root.bind('<Right>',lambda e:self.remote_key(e,'plus')); root.bind('<Return>',lambda e:self.remote_key(e,'enter')); root.bind('<Motion>',lambda e:self.reveal() if self.full else None); root.after(100,self.read_keys)
    def button(self,parent,text,cmd): return tk.Button(parent,text=rtl(text),command=cmd,bg=PANEL,fg=FG,activebackground=ACCENT,activeforeground=FG,relief='flat',padx=7,pady=3)
    def source(self):
        if self.busy: return
        dlg=tk.Toplevel(self.root); dlg.title('Turk Live Lite'); dlg.configure(bg=BG); dlg.transient(self.root); dlg.grab_set(); dlg.resizable(False,False)
        fields={}
        old=urllib.parse.urlsplit(URL.read_text().strip()) if URL.exists() else None
        q=urllib.parse.parse_qs(old.query) if old else {}
        initial={'server':(old.scheme+'://'+old.netloc+old.path.rsplit('/',1)[0]) if old and old.path.endswith('/get.php') else '', 'username':q.get('username',[''])[0], 'password':q.get('password',[''])[0]}
        for i,(key,label) in enumerate((('server','السيرفر (مع المنفذ)'),('username','اسم المستخدم'),('password','كلمة المرور'))):
            tk.Label(dlg,text=rtl(label),bg=BG,fg=FG).grid(row=i,column=1,padx=10,pady=8,sticky='e')
            e=tk.Entry(dlg,width=38,bg=PANEL,fg=FG,insertbackground=FG); e.grid(row=i,column=0,padx=10,pady=8); e.insert(0,initial[key]); fields[key]=e
        visible=tk.BooleanVar(value=False); fields['password'].configure(show='*')
        def toggle(): fields['password'].configure(show='' if visible.get() else '*')
        tk.Checkbutton(dlg,text=rtl('إظهار كلمة المرور'),variable=visible,command=toggle,bg=BG,fg=FG,selectcolor=PANEL,activebackground=BG,activeforeground=FG).grid(row=3,column=0,sticky='w',padx=10)
        fmt=tk.StringVar(value=q.get('output',['hls'])[0] if q.get('output',['hls'])[0] in ('hls','ts') else 'hls')
        ttk.Combobox(dlg,textvariable=fmt,values=('hls','ts'),state='readonly',width=10).grid(row=3,column=1,padx=10)
        def save():
            server=fields['server'].get().strip().rstrip('/')
            if '://' not in server: server='http://'+server
            try:
                p=urllib.parse.urlsplit(server)
                if p.scheme not in ('http','https') or not p.hostname or p.username or p.password or p.query or p.fragment: raise ValueError()
                _=p.port
                user=fields['username'].get().strip(); pw=fields['password'].get().strip()
                if not user or not pw: raise ValueError()
            except ValueError:
                messagebox.showerror('Turk Live Lite',rtl('تحقق من السيرفر واسم المستخدم وكلمة المرور'),parent=dlg); return
            endpoint=server if server.endswith('/get.php') else server+'/get.php'
            u=endpoint+'?'+urllib.parse.urlencode({'username':user,'password':pw,'type':'m3u_plus','output':fmt.get()})
            URL.write_text(u); os.chmod(URL,0o600); dlg.destroy(); self.refresh()
        def m3u():
            u=simpledialog.askstring('Turk Live Lite',rtl('رابط M3U الكامل'),parent=dlg)
            if not u: return
            p=urllib.parse.urlsplit(u.strip())
            if p.scheme not in ('http','https') or not p.hostname: messagebox.showerror('Turk Live Lite',rtl('رابط HTTP أو HTTPS مطلوب'),parent=dlg); return
            URL.write_text(u.strip()); os.chmod(URL,0o600); dlg.destroy(); self.refresh()
        self.button(dlg,'حفظ واتصال',save).grid(row=4,column=1,padx=10,pady=12)
        self.button(dlg,'إدخال رابط M3U كامل',m3u).grid(row=4,column=0,padx=10,pady=12,sticky='w')
        fields['server'].focus_set()
        dlg.bind('<Return>',lambda e:save())
    def refresh(self):
        if self.busy: return
        if not URL.exists(): self.source(); return
        self.busy=True; self.status.set(rtl('جارٍ استيراد الاشتراك...')); threading.Thread(target=self.import_list,args=(URL.read_text().strip(),),daemon=True).start()
    def import_list(self,u):
        c=None
        try:
            c=connect(); c.execute('CREATE TEMP TABLE staging(name,grp,url,kind)'); batch=[]; name=None; group='أخرى'; count=0
            req=urllib.request.Request(u,headers={'User-Agent':'Mozilla/5.0'})
            with urllib.request.urlopen(req,timeout=40) as r:
                for raw in r:
                    line=raw.decode('utf-8-sig',errors='replace').strip()
                    if line.startswith('#EXTINF:'):
                        a=dict(ATTR.findall(line)); name=line.split(',',1)[-1].strip() if ',' in line else a.get('tvg-name',''); group=a.get('group-title') or 'أخرى'
                    elif name is not None and line and not line.startswith('#'):
                        link=urllib.parse.urljoin(u,line); batch.append((name or 'بدون اسم',group,link,category(group,link))); name=None; count+=1
                        if len(batch)>=1000:
                            c.executemany('INSERT INTO staging VALUES(?,?,?,?)',batch); batch.clear(); self.events.put(('progress',count))
            if batch: c.executemany('INSERT INTO staging VALUES(?,?,?,?)',batch)
            if not count: raise ValueError('لم يتم العثور على عناصر M3U صالحة')
            c.execute('DELETE FROM channels'); c.execute('INSERT INTO channels(name,grp,url,kind) SELECT * FROM staging'); c.commit(); self.events.put(('done',count))
        except Exception as e: self.events.put(('error',type(e).__name__))
        finally:
            if c: c.close()
    def poll(self):
        try:
            while True:
                typ,val=self.events.get_nowait()
                if typ=='update_ready': self.updating=False; self.apply_update(val)
                elif typ=='update_error': self.updating=False; messagebox.showerror('Turk Live Lite',rtl('تعذر تحديث التطبيق: '+str(val)))
                elif typ=='progress': self.status.set(rtl(f'استيراد {val:,} عنصر'))
                elif typ=='done': self.busy=False; self.loadgroups(); self.reset(); self.status.set(rtl(f'تم استيراد {val:,} عنصر'))
                else: self.busy=False; self.status.set(rtl('فشل الاستيراد؛ القائمة القديمة محفوظة')); messagebox.showerror('Turk Live Lite',rtl('تعذر تحميل القائمة: '+str(val)))
        except queue.Empty: pass
        self.root.after(150,self.poll)
    def switch(self,k): self.kind.set(k); self.loadgroups(); self.reset()
    def loadgroups(self):
        k=self.kind.get(); sql='SELECT DISTINCT grp FROM channels WHERE '+('url IN (SELECT url FROM favorites)' if k=='المفضلة' else 'kind=?')+' ORDER BY grp'; self.groups=['الكل']+[r[0] for r in self.db.execute(sql,() if k=='المفضلة' else (k,))]; self.groupbox.delete(0,'end'); self.groupbox.insert('end',*[rtl(g) for g in self.groups]); self.groupbox.selection_set(0)
    def debounce(self,*_):
        if self.job: self.root.after_cancel(self.job)
        self.job=self.root.after(300,self.reset)
    def reset(self): self.job=None; self.offset=0; self.show()
    def page(self,n):
        if n>0 and len(self.rows)<PAGE: return
        self.offset=max(0,self.offset+n*PAGE); self.show()
    def show(self):
        k=self.kind.get(); where=['url IN (SELECT url FROM favorites)' if k=='المفضلة' else 'kind=?']; args=[] if k=='المفضلة' else [k]; sel=self.groupbox.curselection()
        if sel and sel[0]>0: where.append('grp=?'); args.append(self.groups[sel[0]])
        for word in self.search.get().split(): where.append('name LIKE ?'); args.append('%'+word+'%')
        self.rows=self.db.execute('SELECT id,name,grp,url FROM channels WHERE '+' AND '.join(where)+' ORDER BY id LIMIT ? OFFSET ?',args+[PAGE,self.offset]).fetchall(); self.tree.delete(*self.tree.get_children())
        for i,(_,name,g,_) in enumerate(self.rows): self.tree.insert('','end',iid=str(i),values=(rtl(name),rtl(g)))
        if not self.busy: self.status.set(rtl(f'{self.offset+1 if self.rows else 0}–{self.offset+len(self.rows)} | {k}'))
    def selected(self):
        s=self.tree.selection(); return self.rows[int(s[0])] if s else None
    def send(self,cmd):
        try:
            with socket.socket(socket.AF_UNIX,socket.SOCK_STREAM) as s:
                s.settimeout(.15); s.connect(str(self.ipc)); s.sendall((json.dumps({'command':cmd})+'\n').encode())
            return True
        except OSError: return False
    def stop(self):
        if self.player and self.player.poll() is None:
            self.player.terminate()
            try: self.player.wait(timeout=.35)
            except subprocess.TimeoutExpired: self.player.kill(); self.player.wait()
        self.player=None; self.ipc.unlink(missing_ok=True); self.playing=None; self.now.set('Turk Live Lite')
    def close(self):
        self.stop(); self.db.close(); self.keyfile.unlink(missing_ok=True); self.lua.unlink(missing_ok=True); self.root.destroy()
    def back(self):
        if self.full: self.fullscreen()
        else: self.stop()
    def fullscreen(self):
        if self.external:
            self.send(['cycle','fullscreen']); return
        self.full=not self.full
        if self.full:
            self.body.forget(self.left); self.body.forget(self.right); self.top.pack_forget(); self.nav.pack_forget(); self.foot.pack_forget(); self.reveal()
        else:
            if self.hidejob: self.root.after_cancel(self.hidejob); self.hidejob=None
            self.reveal(); self.foot.pack(fill='x',padx=12,pady=(0,8))
            self.top.pack(fill='x',padx=12,pady=8,before=self.body); self.nav.pack(fill='x',padx=12,before=self.body)
            self.body.add(self.left,before=self.video,width=175,minsize=100); self.body.add(self.right,before=self.video,width=290,minsize=150)
        self.root.attributes('-fullscreen',self.full)
    def toggle_external(self):
        if self.full: self.fullscreen()
        r=self.playing; self.stop(); self.external=not self.external
        self.now.set(rtl('نافذة مستقلة' if self.external else 'مشغل مدمج'))
        if r: self.start(r)
    def start(self,r):
        if self.player and self.player.poll() is None and self.send(['loadfile',r[3],'replace']):
            self.send(['set_property','pause',False])
        else:
            self.stop(); self.root.update_idletasks()
            args=['mpv','--hwdec=auto','--force-window=yes','--no-terminal','--input-ipc-server='+str(self.ipc),'--script='+str(self.lua)]
            if not self.external and os.environ.get('DISPLAY'): args+=['--wid='+str(self.screen.winfo_id())]
            try: self.player=subprocess.Popen(args+['--',r[3]],stdout=subprocess.DEVNULL,stderr=subprocess.DEVNULL)
            except OSError: messagebox.showerror('Turk Live Lite',rtl('تعذر تشغيل MPV')); return
        self.playing=r; self.now.set(rtl(r[1])); self.reveal()
        try: (BASE/'last.txt').write_text(r[3]); os.chmod(BASE/'last.txt',0o600)
        except OSError: pass
    def play(self):
        r=self.selected()
        if r: self.start(r)
    def zap(self,n):
        if not self.rows: return
        r=self.playing
        i=next((i for i,row in enumerate(self.rows) if r and row[0]==r[0]),None)
        if i is None:
            sel=self.tree.selection(); i=int(sel[0]) if sel else (0 if n<0 else -1)
        target=i+n
        if target>=len(self.rows):
            old=self.offset; self.page(1)
            if old==self.offset: return
            if not self.rows: self.offset=old; self.show(); return
            target=0
        elif target<0:
            if self.offset==0: return
            self.page(-1); target=len(self.rows)-1
        if 0<=target<len(self.rows):
            self.tree.selection_set(str(target)); self.tree.focus(str(target)); self.tree.see(str(target)); self.start(self.rows[target])
    def remote_script(self):
        # MPV has its own keyboard focus; send only fixed key names to Tk.
        path=json.dumps(str(self.keyfile),ensure_ascii=False)
        lines=['local path = '+path,'local function emit(key) local f=io.open(path,"a"); if f then f:write(key.."\\n"); f:close() end end']
        for i,(key,action) in enumerate([('UP','prev'),('DOWN','next'),('PGUP','prev'),('PGDWN','next'),('LEFT','minus'),('RIGHT','plus'),('ENTER','enter'),('ESC','back'),('f','full'),('MOUSE_MOVE','motion')]):
            lines.append('mp.add_forced_key_binding('+json.dumps(key)+', "turk'+str(i)+'", function() emit('+json.dumps(action)+') end)')
        self.lua.write_text('\n'.join(lines))
    def read_keys(self):
        try:
            with self.keyfile.open() as f:
                f.seek(self.keypos); data=f.read(); self.keypos=f.tell()
            for action in data.splitlines(): self.action(action)
        except OSError: pass
        self.root.after(100,self.read_keys)
    def remote_key(self,event,action):
        if isinstance(event.widget,(tk.Entry,ttk.Entry,tk.Listbox,ttk.Treeview)) and not self.full: return
        self.action(action); return 'break'
    def action(self,action):
        if action=='prev': self.zap(-1)
        elif action=='next': self.zap(1)
        elif action=='minus': self.send(['add','volume',-5]); self.reveal()
        elif action=='plus': self.send(['add','volume',5]); self.reveal()
        elif action=='enter':
            if self.playing and not self.external: self.fullscreen()
        elif action=='back':
            if self.external: self.send(['set_property','fullscreen',False]); self.root.lift(); self.root.focus_force()
            elif self.full: self.fullscreen()
            else: self.stop()
        elif action=='full': self.fullscreen()
        elif action=='motion' and self.full: self.reveal()
    def reveal(self):
        if self.hidejob: self.root.after_cancel(self.hidejob); self.hidejob=None
        if not self.nowlabel.winfo_manager(): self.nowlabel.pack(fill='x',pady=3,before=self.screen)
        if not self.controls.winfo_manager(): self.controls.pack(fill='x')
        if not self.modebutton.winfo_manager(): self.modebutton.pack(fill='x')
        if self.full: self.hidejob=self.root.after(5000,self.hide_controls)
    def hide_controls(self):
        self.hidejob=None
        if self.full:
            self.controls.pack_forget(); self.modebutton.pack_forget(); self.nowlabel.pack_forget()
    def resume_last(self):
        p=BASE/'last.txt'
        if not p.exists(): return
        r=self.db.execute('SELECT id,name,grp,url,kind FROM channels WHERE url=? LIMIT 1',(p.read_text(),)).fetchone()
        if not r: return
        self.search.set(''); self.switch(r[4])
        if r[2] in self.groups:
            self.groupbox.selection_clear(0,'end'); self.groupbox.selection_set(self.groups.index(r[2]))
        self.offset=(self.db.execute('SELECT count(*) FROM channels WHERE kind=? AND grp=? AND id<?',(r[4],r[2],r[0])).fetchone()[0]//PAGE)*PAGE
        self.show()
        for i,row in enumerate(self.rows):
            if row[0]==r[0]: self.tree.selection_set(str(i)); self.tree.see(str(i)); break
        self.start(r[:4])
    def settings(self):
        dlg=tk.Toplevel(self.root); dlg.title('Turk Live Lite '+VERSION); dlg.configure(bg=BG); dlg.transient(self.root)
        for label,cmd in [('تحديث التطبيق',self.update_app),('إنشاء اختصار',self.shortcut),('آخر قناة',self.resume_last),('إضافة اشتراك',self.source),('تحديث القوائم',self.refresh)]:
            self.button(dlg,label,lambda cmd=cmd:(dlg.destroy(),cmd())).pack(fill='x',padx=15,pady=5)
    def shortcut(self):
        try:
            target=Path.home()/'lite.py'
            current=Path(__file__).resolve()
            if current!=target.resolve():
                if target.exists(): shutil.copy2(target,BASE/'previous-shortcut.py')
                shutil.copy2(current,target)
            dest=Path.home()/'.local/share/applications/turk-live.desktop'; dest.parent.mkdir(parents=True,exist_ok=True)
            dest.write_text('[Desktop Entry]\\nName=Turk Live Lite\\nExec=python3 "'+str(target)+'"\\nIcon=video-display\\nType=Application\\nTerminal=false\\nCategories=AudioVideo;\\n')
            messagebox.showinfo('Turk Live Lite',rtl('تم إنشاء الاختصار في قائمة التطبيقات'))
        except OSError: messagebox.showerror('Turk Live Lite',rtl('تعذر إنشاء الاختصار'))
    def update_app(self):
        if self.busy or self.updating: return
        if not messagebox.askyesno('Turk Live Lite',rtl('فحص وتنزيل تحديث التطبيق من الموقع الرسمي؟')): return
        self.updating=True
        def work():
            try:
                req=urllib.request.Request(UPDATE_URL,headers={'Cache-Control':'no-cache','User-Agent':'TurkLiveLite/'+VERSION})
                with urllib.request.urlopen(req,timeout=25) as f: data=f.read(1024*1024)
                if not data.startswith(b'#!/usr/bin/env python3') or b'Turk Live Lite' not in data: raise ValueError('invalid file')
                compile(data,'lite.py','exec')
                self.events.put(('update_ready',data))
            except Exception as e: self.events.put(('update_error',type(e).__name__))
        threading.Thread(target=work,daemon=True).start()
    def apply_update(self,data):
        current=Path(__file__).resolve()
        if data==current.read_bytes(): messagebox.showinfo('Turk Live Lite',rtl('أنت تستخدم آخر إصدار متاح')); return
        if self.busy: messagebox.showinfo('Turk Live Lite',rtl('انتظر اكتمال تحديث القوائم')); return
        if not messagebox.askyesno('Turk Live Lite',rtl('تم تنزيل التحديث. تثبيته وإعادة التشغيل؟')): return
        target=Path.home()/'lite.py'; temp=target.with_suffix('.py.new')
        try:
            shutil.copy2(current,BASE/'previous.py'); temp.write_bytes(data); os.replace(temp,target)
            subprocess.Popen([sys.executable,str(target)],start_new_session=True)
            self.close()
        except OSError: messagebox.showerror('Turk Live Lite',rtl('تعذر تثبيت التحديث'))
    def favorite(self):
        r=self.selected()
        if not r: return
        if self.db.execute('SELECT 1 FROM favorites WHERE url=?',(r[3],)).fetchone(): self.db.execute('DELETE FROM favorites WHERE url=?',(r[3],)); self.status.set(rtl('تمت الإزالة من المفضلة'))
        else: self.db.execute('INSERT INTO favorites VALUES(?)',(r[3],)); self.status.set(rtl('تمت الإضافة للمفضلة'))
        self.db.commit()
        if self.kind.get()=='المفضلة': self.loadgroups(); self.reset()

if __name__=='__main__':
    root=tk.Tk(); App(root); root.mainloop()