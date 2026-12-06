#!/usr/bin/env python3
"""Turk Live Lite — single-file Linux IPTV browser; Python 3, Tk, SQLite, MPV."""
import os, re, sqlite3, subprocess, threading, queue, urllib.request, urllib.parse, tkinter as tk
from tkinter import ttk, messagebox, simpledialog
from pathlib import Path
import ctypes, json, socket, unicodedata, sys, shutil, hashlib, time
from functools import lru_cache

# Change the appearance here without rebuilding the application.
NAME='Turk Live Lite | تورك لايف'
BG='#101722'; PANEL='#1b2939'; FG='#f2f6ff'; ACCENT='#327fa8'; MUTED='#a8bed1'
PAGE=100
VERSION='1.3'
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
    c.execute('CREATE TABLE IF NOT EXISTS history(url TEXT PRIMARY KEY,name TEXT,grp TEXT,kind TEXT,seen REAL,position REAL DEFAULT 0)')
    c.execute('CREATE INDEX IF NOT EXISTS history_seen ON history(seen DESC)')
    c.execute('CREATE TABLE IF NOT EXISTS accounts(id INTEGER PRIMARY KEY,name TEXT,source TEXT UNIQUE)')
    c.commit()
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
        self.global_search=False; self.sleepjob=None; self.infojob=None; self.reconnect_count=0; self.manual_stop=True; self.started=0; self.last_position=0; self.last_duration=0; self.grid_favorites=False; self.auto_next=True; self.auto_retry=True; self.retryjob=None; self.last_saved=0
        self.configfile=BASE/'preferences.json'
        try:
            prefs=json.loads(self.configfile.read_text()); self.auto_next=bool(prefs.get('auto_next',True)); self.auto_retry=bool(prefs.get('auto_retry',True)); self.grid_favorites=bool(prefs.get('grid',False))
        except (OSError,ValueError): pass
        if URL.exists():
            old=URL.read_text().strip()
            if old:
                self.db.execute('INSERT OR IGNORE INTO accounts(name,source) VALUES(?,?)',('اشتراك 1',old)); self.db.commit()
        style=ttk.Style(root); style.theme_use('clam'); style.configure('Treeview',background=PANEL,fieldbackground=PANEL,foreground=FG,rowheight=29,borderwidth=0); style.configure('Treeview.Heading',background=BG,foreground=FG); style.map('Treeview',background=[('selected',ACCENT)])
        top=tk.Frame(root,bg=BG); self.top=top; top.pack(fill='x',padx=12,pady=8)
        tk.Label(top,text=rtl(NAME),bg=BG,fg=FG,font=('Sans',18,'bold')).pack(side='right')
        self.button(top,'إضافة اشتراك',self.source).pack(side='left',padx=3); self.button(top,'تحديث القائمة',self.refresh).pack(side='left',padx=3); self.button(top,'الإعدادات',self.settings).pack(side='left',padx=3)
        nav=tk.Frame(root,bg=BG); self.nav=nav; nav.pack(fill='x',padx=12)
        self.kind=tk.StringVar(value='المباشر'); self.search=tk.StringVar()
        for k in ('المباشر','الأفلام','المسلسلات','المفضلة','الأخيرة'):
            self.button(nav,k,lambda k=k:self.switch(k)).pack(side='right',padx=3)
        entry=tk.Entry(nav,textvariable=self.search,bg=PANEL,fg=FG,insertbackground=FG,relief='flat',font=('Sans',12)); entry.pack(side='left',fill='x',expand=True,ipady=6); self.search.trace_add('write',self.debounce); self.scopebutton=self.button(nav,'بحث محلي',self.search_scope); self.scopebutton.pack(side='left',padx=3)
        body=tk.PanedWindow(root,bg=BG,sashwidth=5); self.body=body; body.pack(fill='both',expand=True,padx=12,pady=9)
        left=tk.Frame(body,bg=PANEL); right=tk.Frame(body,bg=PANEL); body.add(left,width=175,minsize=100); body.add(right,width=290,minsize=150); self.left=left; self.right=right
        tk.Label(left,text=rtl('الفئات'),bg=PANEL,fg=MUTED).pack(fill='x',pady=5)
        self.groupbox=tk.Listbox(left,bg=PANEL,fg=FG,selectbackground=ACCENT,relief='flat',highlightthickness=0,exportselection=False); self.groupbox.pack(side='left',fill='both',expand=True); gs=ttk.Scrollbar(left,command=self.groupbox.yview); gs.pack(side='right',fill='y'); self.groupbox.configure(yscrollcommand=gs.set); self.groupbox.bind('<<ListboxSelect>>',lambda e:self.reset())
        self.tree=ttk.Treeview(right,columns=('name','group'),show='headings',selectmode='browse'); self.tree.heading('name',text=rtl('القناة / المحتوى')); self.tree.heading('group',text=rtl('الفئة')); self.tree.column('name',width=240,anchor='e'); self.tree.column('group',width=90,anchor='e'); self.tree.pack(side='left',fill='both',expand=True); ts=ttk.Scrollbar(right,command=self.tree.yview); ts.pack(side='right',fill='y'); self.tree.configure(yscrollcommand=ts.set); self.tree.bind('<Double-1>',lambda e:self.play()); self.tree.bind('<Return>',lambda e:self.play()); self.tree.bind('<Button-3>',lambda e:self.context_menu(e))
        video=tk.Frame(body,bg=BG); self.video=video; body.add(video,minsize=190)
        self.now=tk.StringVar(value='Turk Live Lite'); self.nowlabel=tk.Label(video,textvariable=self.now,bg=BG,fg=FG,wraplength=300); self.nowlabel.pack(fill='x',pady=3); self.quality=tk.StringVar(value=''); self.qualitylabel=tk.Label(video,textvariable=self.quality,bg=BG,fg=MUTED); self.qualitylabel.pack(fill='x')
        self.screen=tk.Frame(video,bg='black',width=300,height=220); self.screen.pack(fill='both',expand=True)
        controls=tk.Frame(video,bg=BG); self.controls=controls; controls.pack(fill='x')
        for label,cmd in [('◀',lambda:self.zap(-1)),('▶',lambda:self.zap(1)),('⏯',lambda:self.send(['cycle','pause'])),('−',lambda:self.send(['add','volume',-5])),('+',lambda:self.send(['add','volume',5])),('▤',self.fullscreen),('⛶',self.fullscreen),('■',self.stop)]:
            self.button(controls,label,cmd).pack(side='left',expand=True,fill='x')
        self.modebutton=self.button(video,'نافذة مستقلة / مدمجة',self.toggle_external); self.modebutton.pack(fill='x'); self.extra=tk.Frame(video,bg=BG); self.extra.pack(fill='x'); self.seekvar=tk.DoubleVar(value=0); self.seeking=False; self.seekbar=ttk.Scale(self.extra,from_=0,to=100,variable=self.seekvar); self.seekbar.pack(fill='x'); self.seekbar.bind('<ButtonPress-1>',lambda e:setattr(self,'seeking',True)); self.seekbar.bind('<ButtonRelease-1>',self.seek_release); self.seekbar.pack_forget(); self.times=tk.StringVar(value=''); self.timelabel=tk.Label(self.extra,textvariable=self.times,bg=BG,fg=MUTED); self.timelabel.pack(fill='x'); self.timelabel.pack_forget(); self.extrabuttons=tk.Frame(self.extra,bg=BG); self.extrabuttons.pack(fill='x');
        for label,cmd in [('لقطة',self.screenshot),('الصوت',lambda:self.tracks('audio')),('الترجمة',lambda:self.tracks('sub')),('النوم',self.sleep_timer)]: self.button(self.extrabuttons,label,cmd).pack(side='left',expand=True,fill='x')
        foot=tk.Frame(root,bg=BG); self.foot=foot; foot.pack(fill='x',padx=12,pady=(0,8)); self.status=tk.StringVar(value=rtl('جاهز')); tk.Label(foot,textvariable=self.status,bg=BG,fg=MUTED).pack(side='left'); self.clock=tk.StringVar(); tk.Label(foot,textvariable=self.clock,bg=BG,fg=MUTED).pack(side='left',padx=5);
        for label,cmd in [('تشغيل',self.play),('♡',self.favorite),('صفحة تالية',lambda:self.page(1)),('صفحة سابقة',lambda:self.page(-1))]: self.button(foot,label,cmd).pack(side='right',padx=3)
        self.loadgroups(); self.show(); root.after(150,self.poll); root.protocol('WM_DELETE_WINDOW',self.close); root.bind('<Escape>',lambda e:self.back()); root.bind('<Prior>',lambda e:self.zap(-1)); root.bind('<Next>',lambda e:self.zap(1)); root.bind('<Up>',lambda e:self.remote_key(e,'prev')); root.bind('<Down>',lambda e:self.remote_key(e,'next')); root.bind('<Left>',lambda e:self.remote_key(e,'minus')); root.bind('<Right>',lambda e:self.remote_key(e,'plus')); root.bind('<Return>',lambda e:self.remote_key(e,'enter')); root.bind('<Motion>',lambda e:self.reveal() if self.full else None); root.after(100,self.read_keys); root.after(1500,self.monitor_player); root.after(1000,self.tick_clock)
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
            dlg.destroy(); self.store_account(u)
        def m3u():
            u=simpledialog.askstring('Turk Live Lite',rtl('رابط M3U الكامل'),parent=dlg)
            if not u: return
            p=urllib.parse.urlsplit(u.strip())
            if p.scheme not in ('http','https') or not p.hostname: messagebox.showerror('Turk Live Lite',rtl('رابط HTTP أو HTTPS مطلوب'),parent=dlg); return
            dlg.destroy(); self.store_account(u.strip())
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
    def switch(self,k): self.kind.set(k); self.loadgroups(); self.reset(); self.tree.configure(displaycolumns=('name',) if k=='المفضلة' and self.grid_favorites else ('name','group'))
    def loadgroups(self):
        k=self.kind.get()
        if k=='المفضلة': sql='SELECT DISTINCT grp FROM channels WHERE url IN (SELECT url FROM favorites) ORDER BY grp'; args=()
        elif k=='الأخيرة': sql='SELECT DISTINCT grp FROM channels WHERE url IN (SELECT url FROM history) ORDER BY grp'; args=()
        else: sql='SELECT DISTINCT grp FROM channels WHERE kind=? ORDER BY grp'; args=(k,)
        self.groups=['الكل']+[r[0] for r in self.db.execute(sql,args)]
        self.groupbox.delete(0,'end'); self.groupbox.insert('end',*[rtl(g) for g in self.groups]); self.groupbox.selection_set(0)
    def debounce(self,*_):
        if self.job: self.root.after_cancel(self.job)
        self.job=self.root.after(300,self.reset)
    def reset(self): self.job=None; self.offset=0; self.show()
    def page(self,n):
        if n>0 and len(self.rows)<PAGE: return
        self.offset=max(0,self.offset+n*PAGE); self.show()
    def show(self):
        k=self.kind.get(); sel=self.groupbox.curselection(); args=[]; where=[]
        if self.global_search and self.search.get().strip(): pass
        elif k=='المفضلة': where.append('url IN (SELECT url FROM favorites)')
        elif k=='الأخيرة': where.append('url IN (SELECT url FROM history)')
        else: where.append('kind=?'); args.append(k)
        if not (self.global_search and self.search.get().strip()) and sel and sel[0]>0: where.append('grp=?'); args.append(self.groups[sel[0]])
        for word in self.search.get().split(): where.append('name LIKE ?'); args.append('%'+word+'%')
        order='(SELECT seen FROM history WHERE history.url=channels.url) DESC,id' if k=='الأخيرة' and not self.global_search else 'id'
        if k=='المسلسلات' and not self.global_search: order='name COLLATE NOCASE,id'
        self.rows=self.db.execute('SELECT id,name,grp,url FROM channels WHERE '+(' AND '.join(where) or '1')+' ORDER BY '+order+' LIMIT ? OFFSET ?',args+[PAGE,self.offset]).fetchall()
        self.tree.delete(*self.tree.get_children())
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
        self.manual_stop=True
        if self.retryjob: self.root.after_cancel(self.retryjob); self.retryjob=None
        self.save_position()
        if self.player and self.player.poll() is None:
            self.player.terminate()
            try: self.player.wait(timeout=.35)
            except subprocess.TimeoutExpired: self.player.kill(); self.player.wait()
        self.player=None; self.ipc.unlink(missing_ok=True); self.playing=None; self.now.set('Turk Live Lite'); self.quality.set(''); self.seekbar.pack_forget(); self.timelabel.pack_forget()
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
        self.save_position()
        if self.player and self.player.poll() is None and self.send(['loadfile',r[3],'replace']):
            self.send(['set_property','pause',False])
        else:
            self.stop(); self.root.update_idletasks()
            args=['mpv','--hwdec=auto','--force-window=yes','--no-terminal','--input-ipc-server='+str(self.ipc),'--script='+str(self.lua)]
            if not self.external and os.environ.get('DISPLAY'): args+=['--wid='+str(self.screen.winfo_id())]
            try: self.player=subprocess.Popen(args+['--',r[3]],stdout=subprocess.DEVNULL,stderr=subprocess.DEVNULL)
            except OSError: messagebox.showerror('Turk Live Lite',rtl('تعذر تشغيل MPV')); return
        self.playing=r; self.now.set(rtl(r[1])); self.manual_stop=False; self.started=time.monotonic(); self.last_position=0; self.last_duration=0; self.last_saved=0; self.reconnect_count=0; self.reveal(); self.record_history(r)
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
        if not self.qualitylabel.winfo_manager(): self.qualitylabel.pack(fill='x',before=self.screen)
        if not self.extra.winfo_manager(): self.extra.pack(fill='x')
        if self.full: self.hidejob=self.root.after(5000,self.hide_controls)
    def hide_controls(self):
        self.hidejob=None
        if self.full:
            self.controls.pack_forget(); self.modebutton.pack_forget(); self.nowlabel.pack_forget(); self.qualitylabel.pack_forget(); self.extra.pack_forget()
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
        for label,cmd in [('تحديث التطبيق',self.update_app),('إنشاء اختصار',self.shortcut),('آخر قناة',self.resume_last),('إضافة اشتراك',self.source),('تحديث القوائم',self.refresh),('الاشتراكات المحفوظة',self.accounts),('إعدادات التشغيل',self.playback_settings),('مؤقت النوم',self.sleep_timer),('تنظيف الكاش',self.clean_cache),('حالة الاشتراك',self.subscription_info)]:
            self.button(dlg,label,lambda cmd=cmd:(dlg.destroy(),cmd())).pack(fill='x',padx=15,pady=5)
    def shortcut(self):
        try:
            target=Path.home()/'lite.py'
            current=Path(__file__).resolve()
            if current!=target.resolve():
                if target.exists(): shutil.copy2(target,BASE/'previous-shortcut.py')
                shutil.copy2(current,target)
            dest=Path.home()/'.local/share/applications/turk-live.desktop'; dest.parent.mkdir(parents=True,exist_ok=True)
            dest.write_text('[Desktop Entry]\nName=Turk Live Lite\nExec=python3 "'+str(target)+'"\nIcon=video-display\nType=Application\nTerminal=false\nCategories=AudioVideo;\n')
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
    def search_scope(self):
        self.global_search=not self.global_search; self.scopebutton.configure(text=rtl('بحث عام' if self.global_search else 'بحث محلي')); self.reset()
    def tick_clock(self):
        self.clock.set(time.strftime('%H:%M')); self.root.after(1000,self.tick_clock)
    def store_account(self,u):
        old=self.db.execute('SELECT id FROM accounts WHERE source=?',(u,)).fetchone()
        if not old:
            n=self.db.execute('SELECT count(*) FROM accounts').fetchone()[0]+1
            self.db.execute('INSERT INTO accounts(name,source) VALUES(?,?)',('اشتراك '+str(n),u)); self.db.commit()
        URL.write_text(u); os.chmod(URL,0o600); self.refresh()
    def accounts(self):
        if self.busy: return
        dlg=tk.Toplevel(self.root); dlg.title('Accounts'); dlg.configure(bg=BG); dlg.transient(self.root)
        rows=self.db.execute('SELECT id,name,source FROM accounts ORDER BY id').fetchall()
        for ident,name,source in rows:
            row=tk.Frame(dlg,bg=BG); row.pack(fill='x',padx=8,pady=3)
            self.button(row,name,lambda u=source:(dlg.destroy(),self.store_account(u))).pack(side='left',fill='x',expand=True)
            def rename(i=ident,n=name):
                v=simpledialog.askstring('Turk Live Lite',rtl('اسم الاشتراك'),initialvalue=n,parent=dlg)
                if v: self.db.execute('UPDATE accounts SET name=? WHERE id=?',(v.strip(),i)); self.db.commit(); dlg.destroy(); self.accounts()
            self.button(row,'تسمية',rename).pack(side='right')
        self.button(dlg,'إضافة اشتراك',lambda:(dlg.destroy(),self.source())).pack(fill='x',padx=8,pady=5)
    def subscription_info(self):
        if not URL.exists(): messagebox.showinfo('Turk Live Lite',rtl('لا يوجد اشتراك محفوظ')); return
        u=urllib.parse.urlsplit(URL.read_text().strip()); count=self.db.execute('SELECT count(*) FROM channels').fetchone()[0]
        messagebox.showinfo('Turk Live Lite',rtl('السيرفر: '+str(u.hostname or '')+'\nالعناصر: '+str(count)+'\nانتهاء الاشتراك: غير متاح من قائمة M3U'))
    def save_prefs(self):
        self.configfile.write_text(json.dumps({'auto_next':self.auto_next,'auto_retry':self.auto_retry,'grid':self.grid_favorites}))
    def playback_settings(self):
        dlg=tk.Toplevel(self.root); dlg.title('Playback'); dlg.configure(bg=BG); dlg.transient(self.root)
        options=[('تشغيل الحلقة التالية تلقائيا','auto_next'),('إعادة الاتصال تلقائيا','auto_retry'),('المفضلة: عرض مختصر','grid_favorites')]
        for label,key in options:
            v=tk.BooleanVar(value=getattr(self,key))
            def change(k=key,val=v):
                setattr(self,k,val.get()); self.save_prefs()
                if k=='grid_favorites' and self.kind.get()=='المفضلة': self.switch('المفضلة')
            cb=tk.Checkbutton(dlg,text=rtl(label),variable=v,command=change,bg=BG,fg=FG,selectcolor=PANEL,activebackground=BG,activeforeground=FG); cb.var=v; cb.pack(anchor='w',padx=15,pady=8)
        self.button(dlg,'إغلاق',dlg.destroy).pack(fill='x',padx=10,pady=6)
    def clean_cache(self):
        rtl.cache_clear(); self.status.set(rtl('تم تنظيف ذاكرة العرض؛ الاشتراك محفوظ'))
    def query_player(self,prop):
        try:
            with socket.socket(socket.AF_UNIX,socket.SOCK_STREAM) as s:
                s.settimeout(.12); s.connect(str(self.ipc)); s.sendall((json.dumps({'command':['get_property',prop],'request_id':1})+'\n').encode())
                data=b''
                while len(data)<262144:
                    part=s.recv(4096)
                    if not part: break
                    data+=part
                    while b'\n' in data:
                        line,data=data.split(b'\n',1); obj=json.loads(line)
                        if obj.get('request_id')==1: return obj.get('data')
        except (OSError,ValueError): pass
        return None
    def record_history(self,r):
        k=category(r[2],r[3])
        row=self.db.execute('SELECT position FROM history WHERE url=?',(r[3],)).fetchone()
        old=row[0] if row else 0
        self.db.execute('INSERT OR REPLACE INTO history VALUES(?,?,?,?,?,?)',(r[3],r[1],r[2],k,time.time(),old)); self.db.commit()
        self.resume_pending=old if k!='المباشر' and old>10 else 0
        if self.resume_pending and not messagebox.askyesno('Turk Live Lite',rtl('متابعة من مكان التوقف؟')): self.resume_pending=0
    def save_position(self):
        if not self.playing or category(self.playing[2],self.playing[3])=='المباشر': return
        pos=self.last_position
        if pos>0 and self.last_duration>0:
            if pos>=self.last_duration-10: pos=0
            self.db.execute('UPDATE history SET position=? WHERE url=?',(pos,self.playing[3])); self.db.commit()
    def seek_release(self,event):
        self.seeking=False
        if self.last_duration>0: self.send(['seek',self.seekvar.get(),'absolute-percent'])
    def monitor_player(self):
        try:
            if self.playing and self.player:
                vod=category(self.playing[2],self.playing[3])!='المباشر'
                if self.player.poll() is not None:
                    r=self.playing; elapsed=time.monotonic()-self.started
                    ended=vod and self.last_duration>0 and self.last_position>=self.last_duration-15
                    if ended:
                        self.save_position(); self.manual_stop=True; self.player=None
                        if self.auto_next and category(r[2],r[3])=='المسلسلات': self.zap(1)
                    elif not self.manual_stop and self.auto_retry and self.reconnect_count<3:
                        tries=self.reconnect_count+1; self.player=None; self.start(r); self.reconnect_count=tries
                    else: self.player=None; self.quality.set(rtl('توقف البث'))
                else:
                    h=self.query_player('height'); w=self.query_player('width')
                    if isinstance(h,(int,float)) and isinstance(w,(int,float)):
                        q='4K' if h>=2160 else 'FHD' if h>=1080 else 'HD' if h>=720 else 'SD'
                        self.quality.set(f'{q} | {int(w)} × {int(h)}')
                        if time.monotonic()-self.started>25: self.reconnect_count=0
                    if vod:
                        pos=self.query_player('time-pos'); dur=self.query_player('duration')
                        if isinstance(pos,(int,float)) and isinstance(dur,(int,float)) and dur>0:
                            self.last_position=pos; self.last_duration=dur
                            if getattr(self,'resume_pending',0)>0:
                                self.send(['seek',self.resume_pending,'absolute']); self.resume_pending=0
                            if not self.seekbar.winfo_manager(): self.seekbar.pack(fill='x',before=self.extrabuttons); self.timelabel.pack(fill='x',before=self.extrabuttons)
                            if not self.seeking: self.seekvar.set(100*pos/dur)
                            self.times.set(time.strftime('%H:%M:%S',time.gmtime(pos))+' / '+time.strftime('%H:%M:%S',time.gmtime(dur)))
                            if time.monotonic()-self.last_saved>15: self.save_position(); self.last_saved=time.monotonic()
                    else: self.seekbar.pack_forget(); self.timelabel.pack_forget()
        finally: self.root.after(1800,self.monitor_player)
    def screenshot(self):
        if not self.playing: return
        dest=Path.home()/'TurkLive-Screenshots'; dest.mkdir(exist_ok=True)
        path=dest/(time.strftime('%Y%m%d-%H%M%S')+'.png')
        if self.send(['screenshot-to-file',str(path),'video']): self.status.set(rtl('تم إرسال أمر التقاط الصورة'))
    def tracks(self,kind):
        tracks=self.query_player('track-list') or []
        dlg=tk.Toplevel(self.root); dlg.title('Tracks'); dlg.configure(bg=BG); dlg.transient(self.root)
        prop='aid' if kind=='audio' else 'sid'
        self.button(dlg,'إيقاف',lambda:(self.send(['set_property',prop,'no']),dlg.destroy())).pack(fill='x',padx=10,pady=4)
        for t in tracks:
            if t.get('type')!=kind: continue
            label=str(t.get('id'))+' '+str(t.get('lang',''))+' '+str(t.get('title',''))
            self.button(dlg,label,lambda i=t.get('id'):(self.send(['set_property',prop,i]),dlg.destroy())).pack(fill='x',padx=10,pady=4)
    def sleep_timer(self):
        n=simpledialog.askinteger('Turk Live Lite',rtl('دقائق مؤقت النوم (0 للإلغاء)'),minvalue=0,maxvalue=720,parent=self.root)
        if n is None: return
        if self.sleepjob: self.root.after_cancel(self.sleepjob); self.sleepjob=None
        if n: self.sleepjob=self.root.after(n*60000,self.stop)
        self.status.set(rtl('تم ضبط مؤقت النوم' if n else 'تم إلغاء المؤقت'))
    def context_menu(self,event):
        iid=self.tree.identify_row(event.y)
        if not iid: return
        self.tree.selection_set(iid)
        menu=tk.Menu(self.root,tearoff=0); menu.add_command(label=rtl('تشغيل'),command=self.play); menu.add_command(label=rtl('المفضلة'),command=self.favorite); menu.tk_popup(event.x_root,event.y_root)
    def favorite(self):
        r=self.selected()
        if not r: return
        if self.db.execute('SELECT 1 FROM favorites WHERE url=?',(r[3],)).fetchone(): self.db.execute('DELETE FROM favorites WHERE url=?',(r[3],)); self.status.set(rtl('تمت الإزالة من المفضلة'))
        else: self.db.execute('INSERT INTO favorites VALUES(?)',(r[3],)); self.status.set(rtl('تمت الإضافة للمفضلة'))
        self.db.commit()
        if self.kind.get()=='المفضلة': self.loadgroups(); self.reset()

if __name__=='__main__':
    root=tk.Tk(); App(root); root.mainloop()