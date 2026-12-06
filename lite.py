#!/usr/bin/env python3
"""Turk Live Lite — single-file Linux IPTV browser; Python 3, Tk, SQLite, MPV."""
import os, re, sqlite3, subprocess, threading, queue, urllib.request, urllib.parse, tkinter as tk
from tkinter import ttk, messagebox, simpledialog
from pathlib import Path
import ctypes, json, socket, unicodedata, sys, shutil, hashlib, time, base64, hmac
from functools import lru_cache
import fcntl, signal

# Change the appearance here without rebuilding the application.
NAME='Turk Live Lite | تورك لايف'
BG='#101722'; PANEL='#1b2939'; FG='#f2f6ff'; ACCENT='#327fa8'; MUTED='#a8bed1'
PAGE=100
BAR='#252b32'; BAR_HOVER='#364c56'; BAR_ACCENT='#39c3c9'
QUALITY_MODES={'auto':None,'low':'min','medium':'1800000','hd':'3500000','high':'max'}
VERSION='2.1.5'
UPDATE_URL='https://turknet.live/lite.py'
LOGO64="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"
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
    c.execute('CREATE TABLE IF NOT EXISTS locked_channels(url TEXT PRIMARY KEY)')
    c.execute('CREATE TABLE IF NOT EXISTS hidden_groups(kind TEXT,grp TEXT,PRIMARY KEY(kind,grp))')
    c.execute('CREATE TABLE IF NOT EXISTS group_order(kind TEXT,grp TEXT,position INTEGER,PRIMARY KEY(kind,grp))')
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
        self.yt_page=False; self.yt_kids=False; self.yt_serial=0; self.yt_rows=[]; self.yt_quality='360'; self.yt_proc=None; self.starting=False; self.closing=False; self.content_cards=True; self.on_home=False; self.quality_mode='auto'; self.lists_hidden=False; self.approved_url=None; self.global_search=False; self.sleepjob=None; self.infojob=None; self.reconnect_count=0; self.manual_stop=True; self.started=0; self.last_position=0; self.last_duration=0; self.grid_favorites=False; self.auto_next=True; self.auto_retry=True; self.retryjob=None; self.last_saved=0
        self.configfile=BASE/'preferences.json'
        try:
            prefs=json.loads(self.configfile.read_text()); self.auto_next=bool(prefs.get('auto_next',True)); self.auto_retry=bool(prefs.get('auto_retry',True)); self.grid_favorites=bool(prefs.get('grid',False)); self.content_cards=bool(prefs.get('content_cards',True)); self.quality_mode=prefs.get('quality_mode','auto'); self.quality_mode=self.quality_mode if self.quality_mode in QUALITY_MODES else 'auto'
        except (OSError,ValueError): pass
        if URL.exists():
            old=URL.read_text().strip()
            if old:
                self.db.execute('INSERT OR IGNORE INTO accounts(name,source) VALUES(?,?)',('اشتراك 1',old)); self.db.commit()
        style=ttk.Style(root); style.theme_use('clam'); style.configure('Treeview',background=PANEL,fieldbackground=PANEL,foreground=FG,rowheight=29,borderwidth=0); style.configure('Treeview.Heading',background=BG,foreground=FG); style.map('Treeview',background=[('selected',ACCENT)])
        top=tk.Frame(root,bg=BG); self.top=top; top.pack(fill='x',padx=12,pady=8)
        try:
            self.logo_path=BASE/'turk-live.png'; self.logo_path.write_bytes(base64.b64decode(LOGO64))
            self.logo_full=tk.PhotoImage(data=LOGO64); root.iconphoto(True,self.logo_full)
            factor=max(1,self.logo_full.width()//36); self.logo_small=self.logo_full.subsample(factor,factor)
            tk.Label(top,image=self.logo_small,bg=BG).pack(side='right',padx=5)
        except (OSError,ValueError,tk.TclError): self.logo_path=None
        tk.Label(top,text=rtl(NAME),bg=BG,fg=FG,font=('Sans',16,'bold')).pack(side='right')
        homebtn=self.button(top,'⌂',self.show_home); homebtn.configure(font=('Sans',22,'bold'),fg='#7ce6e9',padx=13,pady=1); homebtn.pack(side='left',padx=3); self.button(top,'إضافة اشتراك',self.source).pack(side='left',padx=3); self.button(top,'تحديث القائمة',self.refresh).pack(side='left',padx=3); self.button(top,'الإعدادات',self.settings).pack(side='left',padx=3)
        nav=tk.Frame(root,bg=BG); self.nav=nav; nav.pack(fill='x',padx=12)
        self.kind=tk.StringVar(value='المباشر'); self.search=tk.StringVar()
        for k in ('المباشر','الأفلام','المسلسلات','المفضلة','الأخيرة'):
            self.button(nav,k,lambda k=k:self.switch(k)).pack(side='right',padx=3)
        entry=tk.Entry(nav,textvariable=self.search,bg=PANEL,fg=FG,insertbackground=FG,relief='flat',font=('Sans',12)); entry.pack(side='left',fill='x',expand=True,ipady=6); self.search.trace_add('write',self.debounce); self.scopebutton=self.button(nav,'بحث محلي',self.search_scope); self.scopebutton.pack(side='left',padx=3)
        body=tk.PanedWindow(root,bg=BG,sashwidth=5); self.body=body; body.pack(fill='both',expand=True,padx=12,pady=9)
        left=tk.Frame(body,bg=PANEL); right=tk.Frame(body,bg=PANEL); body.add(left,width=175,minsize=100); body.add(right,width=290,minsize=150); self.left=left; self.right=right
        tk.Label(left,text=rtl('الفئات'),bg=PANEL,fg=MUTED).pack(fill='x',pady=5)
        self.groupbox=tk.Listbox(left,bg=PANEL,fg=FG,selectbackground=ACCENT,relief='flat',highlightthickness=0,exportselection=False); self.groupbox.pack(side='left',fill='both',expand=True); gs=ttk.Scrollbar(left,command=self.groupbox.yview); gs.pack(side='right',fill='y'); self.groupbox.configure(yscrollcommand=gs.set); self.groupbox.bind('<<ListboxSelect>>',lambda e:self.reset()); self.groupbox.bind('<Button-3>',self.group_menu)
        self.tree=ttk.Treeview(right,columns=('name','group'),show='headings',selectmode='browse'); self.tree.heading('name',text=rtl('القناة / المحتوى')); self.tree.heading('group',text=rtl('الفئة')); self.tree.column('name',width=240,anchor='e'); self.tree.column('group',width=90,anchor='e'); self.tree.pack(side='left',fill='both',expand=True); ts=ttk.Scrollbar(right,command=self.tree.yview); ts.pack(side='right',fill='y'); self.tree.configure(yscrollcommand=ts.set); self.tree.bind('<Double-1>',lambda e:self.play()); self.tree.bind('<Return>',lambda e:self.play()); self.tree.bind('<Button-3>',lambda e:self.context_menu(e))
        self.viewbar=tk.Frame(right,bg=PANEL); self.viewbutton=self.button(self.viewbar,'▦ / ≡',self.toggle_content_view); self.viewbutton.pack(side='right',padx=2); self.viewbar.pack(fill='x',before=self.tree)
        self.cardview=tk.Canvas(right,bg=PANEL,highlightthickness=0,takefocus=True); self.cardscroll=ttk.Scrollbar(right,command=self.cardview.yview); self.cardview.configure(yscrollcommand=self.cardscroll.set); self.cardview.bind('<Configure>',lambda e:self.render_content()); self.cardview.bind('<Button-1>',self.card_click); self.cardview.bind('<Double-1>',lambda e:self.play()); self.cardview.bind('<Button-3>',self.card_context); self.cardview.bind('<Return>',lambda e:(self.play(),'break')[1]); self.cardview.bind('<Button-4>',lambda e:self.cardview.yview_scroll(-3,'units')); self.cardview.bind('<Button-5>',lambda e:self.cardview.yview_scroll(3,'units'))
        for key,delta in (('Up',-2),('Down',2),('Left',-1),('Right',1)): self.cardview.bind('<'+key+'>',lambda e,d=delta:self.card_step(d))
        self.tree_scroll=ts
        video=tk.Frame(body,bg=BG); self.video=video; body.add(video,minsize=190)
        self.now=tk.StringVar(value='Turk Live Lite'); self.nowlabel=tk.Label(video,textvariable=self.now,bg=BG,fg=FG,wraplength=300); self.nowlabel.pack(fill='x',pady=3); self.quality=tk.StringVar(value=''); self.qualitylabel=tk.Label(video,textvariable=self.quality,bg=BG,fg=MUTED); self.qualitylabel.pack(fill='x')
        self.screen=tk.Frame(video,bg='black',width=300,height=220); self.screen.pack(fill='both',expand=True)
        # Compact charcoal dock; no compositor or extra GUI libraries required.
        self.dock=tk.Frame(video,bg=BAR,highlightthickness=1,highlightbackground='#35434b'); self.dock.pack(fill='x',padx=2,pady=2)
        self.extra=tk.Frame(self.dock,bg=BAR); self.extra.pack(fill='x')
        self.seekvar=tk.DoubleVar(value=0); self.seeking=False
        style.configure('Lite.Horizontal.TScale',background=BAR,troughcolor='#44535c',sliderlength=12,borderwidth=0)
        self.seekbar=ttk.Scale(self.extra,from_=0,to=100,variable=self.seekvar,style='Lite.Horizontal.TScale')
        self.seekbar.bind('<ButtonPress-1>',lambda e:setattr(self,'seeking',True)); self.seekbar.bind('<ButtonRelease-1>',self.seek_release)
        self.times=tk.StringVar(value=''); self.timelabel=tk.Label(self.extra,textvariable=self.times,bg=BAR,fg=MUTED,font=('Sans',8))
        self.extrabuttons=tk.Frame(self.extra,bg=BAR); self.extrabuttons.pack(fill='x')
        controls=tk.Frame(self.dock,bg=BAR); self.controls=controls; controls.pack(fill='x')
        items=[('▤','القوائم',self.toggle_lists),('◀','السابق',lambda:self.zap(-1)),('⏯','تشغيل / إيقاف مؤقت',lambda:self.send(['cycle','pause'])),('▶','التالي',lambda:self.zap(1)),('−','خفض الصوت',lambda:self.send(['add','volume',-5])),('+','رفع الصوت',lambda:self.send(['add','volume',5])),('◉','لقطة شاشة',self.screenshot),('♫','الصوت',lambda:self.tracks('audio')),('CC','الترجمة',lambda:self.tracks('sub')),('◷','مؤقت النوم',self.sleep_timer),('HD','جودة البث',self.quality_settings),('▣','مشغل مستقل / مدمج',self.toggle_external),('⛶','ملء الشاشة',self.fullscreen),('■','إيقاف',self.stop)]
        for i,(glyph,label,cmd) in enumerate(items):
            btn=self.dock_button(controls,glyph,label,cmd)
            # Two short rows keep icons accessible in a narrow embedded pane.
            btn.grid(row=i//7,column=i%7,sticky='ew',padx=1,pady=1)
            controls.grid_columnconfigure(i%7,weight=1)
            if glyph=='HD': self.qualitybutton=btn
        foot=tk.Frame(root,bg=BG); self.foot=foot; foot.pack(fill='x',padx=12,pady=(0,8)); self.status=tk.StringVar(value=rtl('جاهز')); tk.Label(foot,textvariable=self.status,bg=BG,fg=MUTED).pack(side='left'); self.clock=tk.StringVar(); tk.Label(foot,textvariable=self.clock,bg=BG,fg=MUTED).pack(side='left',padx=5);
        for label,cmd in [('تشغيل',self.play),('♡',self.favorite),('صفحة تالية',lambda:self.page(1)),('صفحة سابقة',lambda:self.page(-1))]: self.button(foot,label,cmd).pack(side='right',padx=3)
        self.build_home(); self.loadgroups(); self.show(); self.show_home(); root.after(150,self.poll); root.protocol('WM_DELETE_WINDOW',self.close); root.bind('<Escape>',lambda e:self.back()); root.bind('<Prior>',lambda e:self.zap(-1)); root.bind('<Next>',lambda e:self.zap(1)); root.bind('<Up>',lambda e:self.remote_key(e,'prev')); root.bind('<Down>',lambda e:self.remote_key(e,'next')); root.bind('<Left>',lambda e:self.remote_key(e,'minus')); root.bind('<Right>',lambda e:self.remote_key(e,'plus')); root.bind('<Return>',lambda e:self.remote_key(e,'enter')); root.bind('<Motion>',lambda e:self.reveal() if self.full else None); root.bind('<F2>',lambda e:self.toggle_lists()); root.after(100,self.read_keys); root.after(1500,self.monitor_player); root.after(1000,self.tick_clock)
    def build_home(self):
        self.home=tk.Frame(self.root,bg=BG)
        self.hero=tk.Canvas(self.home,bg=BG,highlightthickness=0,takefocus=False,height=105)
        self.hero.pack(fill='x',padx=14,pady=(5,0))
        self.hero.bind('<Configure>',self.draw_hero)
        self.homegrid=tk.Frame(self.home,bg=BG); self.homegrid.pack(fill='both',expand=True,padx=14,pady=6)
        self.cards=[]
        items=[('المباشر','tv','#24536a',lambda:self.switch('المباشر')),('الأفلام','film','#45416c',lambda:self.switch('الأفلام')),('المسلسلات','series','#24615c',lambda:self.switch('المسلسلات')),('YouTube','youtube','#63252e',lambda:self.open_youtube(False)),('YouTube Kids','kids','#493655',lambda:self.open_youtube(True)),('المفضلة','heart','#38485e',lambda:self.switch('المفضلة')),('آخر مشاهدة','history','#354b63',lambda:self.switch('الأخيرة')),('البحث العام','search','#285365',self.open_search)]
        for i,(title,icon,color,cmd) in enumerate(items):
            card=tk.Canvas(self.homegrid,bg=BG,highlightthickness=0,takefocus=True,cursor='hand2',width=125,height=88)
            row=0 if i<3 else 1 if i<5 else 2; col=(2-i)*2 if i<3 else (4-i)*3 if i<5 else (7-i)*2; span=3 if 3<=i<5 else 2
            card.grid(row=row,column=col,columnspan=span,sticky='nsew',padx=5,pady=4)
            self.homegrid.grid_rowconfigure(row,weight=1)
            for j in range(6): self.homegrid.grid_columnconfigure(j,weight=1)
            card.title=title; card.glyph=icon; card.tint=color; card.command=cmd; card.hot=False
            card.bind('<Configure>',lambda e,w=card:self.draw_card(w))
            card.bind('<Enter>',lambda e,w=card:self.card_highlight(w,True))
            card.bind('<Leave>',lambda e,w=card:self.card_highlight(w,False))
            card.bind('<FocusIn>',lambda e,w=card:self.draw_card(w))
            card.bind('<FocusOut>',lambda e,w=card:self.draw_card(w))
            card.bind('<Button-1>',lambda e,fn=cmd:fn())
            card.bind('<Return>',lambda e,fn=cmd:(fn(),'break')[1])
            card.bind('<space>',lambda e,fn=cmd:(fn(),'break')[1])
            self.cards.append(card)
        for i,card in enumerate(self.cards):
            for key,delta in (('Left',1),('Right',-1),('Up',-3),('Down',3)):
                card.bind('<'+key+'>',lambda e,j=i,d=delta:(self.cards[max(0,min(len(self.cards)-1,j+d))].focus_set(),'break')[1])
        self.homeinfo=tk.StringVar(); tk.Label(self.home,textvariable=self.homeinfo,bg=BG,fg=MUTED,font=('Sans',9)).pack(pady=(0,8))
    def rounded(self,cv,x,y,X,Y,r,**kw):
        r=max(1,min(r,(X-x)/2,(Y-y)/2))
        points=[x+r,y,X-r,y,X,y,X,y+r,X,Y-r,X,Y,X-r,Y,x+r,Y,x,Y,x,Y-r,x,y+r,x,y,x+r,y]
        return cv.create_polygon(points,smooth=True,splinesteps=10,**kw)
    def blend(self,a,b,t):
        v=[round(int(a[i:i+2],16)*(1-t)+int(b[i:i+2],16)*t) for i in (1,3,5)]
        return '#%02x%02x%02x'%tuple(v)
    def draw_hero(self,event=None):
        cv=self.hero; cv.delete('all'); w=cv.winfo_width(); h=cv.winfo_height()
        if w<5 or h<5: return
        for i in range(12):
            col=self.blend('#192e47','#10202d',i/11); cv.create_rectangle(0,i*h/12,w,(i+1)*h/12,fill=col,outline='')
        cv.create_line(0,h-1,w,h-1,fill='#2b5c68')
        cv.create_oval(-45,-150,240,130,outline='#24485b',width=2)
        if getattr(self,'logo_full',None): cv.create_image(w-58,h/2,image=self.logo_small)
        cv.create_text(w-100,h*.36,text='Turk Live Lite',anchor='e',fill=FG,font=('Sans',22,'bold'))
        cv.create_text(w-100,h*.70,text=rtl('تجربة مشاهدة خفيفة وأنيقة'),anchor='e',fill='#93d9dc',font=('Sans',11))
        cv.create_text(14,h*.72,text='V'+VERSION,anchor='w',fill=MUTED,font=('Sans',10))
    def card_highlight(self,card,value):
        card.hot=value; self.draw_card(card)
    def draw_card(self,cv):
        cv.delete('all'); w=cv.winfo_width(); h=cv.winfo_height()
        if w<16 or h<16: return
        hot=cv.hot or self.root.focus_get()==cv
        color=self.blend(BG,cv.tint,.80 if hot else .60); edge='#63dce0' if hot else self.blend(color,'#b6deeb',.28)
        self.rounded(cv,3,5,w-2,h-1,13,fill='#0a101a',outline='')
        self.rounded(cv,2,2,w-4,h-5,13,fill=color,outline=edge,width=2 if hot else 1)
        # Static highlights simulate glass on legacy Tk without alpha compositing.
        for i in range(5):
            y=7+i*3; col=self.blend(color,'#ccefff',(.23-i*.03) if hot else (.17-i*.023))
            cv.create_line(14,y,w-16,y,fill=col,width=2)
        cv.create_line(14,7,w*.55,7,fill='#86c9d1' if hot else '#739aa7')
        x=w/2; y=h*.39; s=max(9,min(20,h*.16)); ink='#d6f9ff' if hot else '#bddfe9'
        self.draw_glyph(cv,cv.glyph,x,y,s,ink)
        cv.create_text(x,h*.77,text=rtl(cv.title),fill=FG,font=('Sans',max(10,min(16,int(h*.12))),'bold'))
    def draw_glyph(self,c,g,x,y,s,ink):
        def line(*a): c.create_line(*a,fill=ink,width=2,smooth=False,capstyle='round',joinstyle='round')
        if g=='tv':
            self.rounded(c,x-s,y-s*.7,x+s,y+s*.65,4,fill='',outline=ink,width=2); line(x-s*.4,y+s,x+s*.4,y+s); line(x,y+s*.65,x,y+s)
        elif g=='film':
            c.create_rectangle(x-s,y-s*.8,x+s,y+s*.8,outline=ink,width=2)
            for j in (-.5,0,.5):
                line(x-s,y+j*s,x-s*.65,y+j*s); line(x+s*.65,y+j*s,x+s,y+j*s)
            c.create_polygon(x-s*.28,y-s*.45,x+s*.45,y,x-s*.28,y+s*.45,fill=ink,outline='')
        elif g=='series':
            c.create_rectangle(x-s,y-s*.28,x+s,y+s*.85,outline=ink,width=2); line(x-s,y-s*.3,x+s*.75,y-s); line(x-s,y-s*.3,x+s,y-s*.3)
            for j in (-.6,0,.6): line(x+j*s,y-s*.3,x+(j-.2)*s,y-s*.7)
        elif g=='heart':
            pts=[x,y+s*.85,x-s,y-s*.05,x-s*.9,y-s*.7,x-s*.45,y-s*.9,x,y-s*.48,x+s*.45,y-s*.9,x+s*.9,y-s*.7,x+s,y-s*.05,x,y+s*.85]
            c.create_polygon(pts,smooth=True,fill='',outline=ink,width=2)
        elif g=='history':
            c.create_oval(x-s*.8,y-s*.8,x+s*.8,y+s*.8,outline=ink,width=2); line(x,y-s*.5,x,y,x+s*.45,y+s*.25)
        elif g in ('youtube','kids'):
            self.rounded(c,x-s,y-s*.7,x+s,y+s*.7,5,fill='#e74747' if g=='youtube' else '#e09b58',outline=''); c.create_polygon(x-s*.27,y-s*.4,x+s*.43,y,x-s*.27,y+s*.4,fill='white',outline='')
        elif g=='search':
            c.create_oval(x-s,y-s,x+s*.4,y+s*.4,outline=ink,width=2); line(x+s*.2,y+s*.2,x+s,y+s)
    def show_home(self):
        if self.yt_page: self.leave_youtube()
        if self.on_home: return
        if self.full: self.fullscreen()
        if self.playing: self.stop()
        self.nav.pack_forget(); self.body.pack_forget(); self.foot.pack_forget()
        self.home.pack(fill='both',expand=True,padx=7,pady=5); self.on_home=True
        self.homeinfo.set(rtl(('الاشتراك محفوظ' if URL.exists() else 'أضف اشتراكك للبدء')+'  |  Turk Live Lite '+VERSION))
        self.cards[0].focus_set()
    def leave_home(self):
        if not self.on_home: return
        self.on_home=False; self.home.pack_forget()
        self.nav.pack(fill='x',padx=12); self.body.pack(fill='both',expand=True,padx=12,pady=9); self.foot.pack(fill='x',padx=12,pady=(0,8)); self.set_lists(True)
    def open_search(self):
        self.switch('المباشر')
        if not self.global_search: self.search_scope()
        for w in self.nav.winfo_children():
            if isinstance(w,tk.Entry): w.focus_set(); break
    def rollback_lite(self):
        backup=BASE/'previous.py'
        if not backup.exists(): messagebox.showinfo('Turk Live Lite',rtl('لا توجد نسخة احتياطية محلية')); return
        try:
            data=backup.read_bytes(); compile(data,str(backup),'exec')
            self.apply_update(data)
        except (OSError,SyntaxError): messagebox.showerror('Turk Live Lite',rtl('النسخة الاحتياطية غير صالحة'))
    def open_youtube(self,kids):
        self.leave_youtube()
        if self.full: self.fullscreen()
        self.stop(); self.home.pack_forget(); self.nav.pack_forget(); self.body.pack_forget(); self.foot.pack_forget(); self.on_home=False
        self.yt_page=True; self.yt_kids=kids; self.yt_full=False; self.yt_limit=12; self.yt_last_title=''; self.yt_attempt=0; self.yt_busy=False; self.yt_done=False; self.yt_failed=set(); self.yt_offset=0; self.yt_topic=''; self.yt_cache={}; self.yt_display_map=[]; self.yt_last_query=''; self.yt_cancel=threading.Event(); self.yt_verified={}
        self.yt_frame=tk.Frame(self.root,bg=BG); self.yt_frame.pack(fill='both',expand=True,padx=10,pady=5)
        bar=tk.Frame(self.yt_frame,bg=BG); self.yt_bar=bar; bar.pack(fill='x')
        tk.Label(bar,text='YouTube Kids • curated' if kids else 'YouTube Lite',fg='#ff7373',bg=BG,font=('Sans',16,'bold')).pack(side='right',padx=8)
        self.button(bar,'⌂',self.show_home).pack(side='left')
        self.yt_note=tk.StringVar(value=rtl('مقترحات للأطفال • البحث مفتوح ويحتاج إشراف الأهل' if kids else 'بحث دون تسجيل دخول'))
        self.yt_label=tk.Label(self.yt_frame,textvariable=self.yt_note,bg=BG,fg=MUTED,wraplength=500); self.yt_label.pack(fill='x',pady=3)
        querybar=tk.Frame(self.yt_frame,bg=BG); self.yt_querybar=querybar; querybar.pack(fill='x',pady=4)
        self.yt_query=tk.StringVar()
        entry=tk.Entry(querybar,textvariable=self.yt_query,bg=PANEL,fg=FG,insertbackground=FG,font=('Sans',12),justify='right'); entry.pack(side='right',fill='x',expand=True); entry.bind('<Return>',lambda e:(self.youtube_search(),'break')[1])
        self.button(querybar,'بحث',self.youtube_search).pack(side='right',padx=3)
        self.yt_qvar=tk.StringVar(value='360')
        ttk.Combobox(querybar,textvariable=self.yt_qvar,values=('144','240','360'),state='readonly',width=5).pack(side='left')
        self.yt_topics=tk.Frame(self.yt_frame,bg=BG); self.yt_topics.pack(fill='x',pady=3)
        for label,query in [('مقترحات',''),('كرتون','كرتون'),('أناشيد','أناشيد'),('تعليم','تعليم')]: self.button(self.yt_topics,label,lambda q=query:self.youtube_topic(q)).pack(side='right',padx=2)
        self.button(self.yt_topics,'المزيد',self.youtube_more).pack(side='left',padx=2)
        area=tk.PanedWindow(self.yt_frame,bg=BG,sashwidth=4); self.yt_area=area; area.pack(fill='both',expand=True)
        left=tk.Frame(area,bg=PANEL); right=tk.Frame(area,bg=BG); self.yt_left=left; self.yt_right=right; area.add(left,minsize=160,width=310); area.add(right,minsize=200)
        self.yt_list=tk.Listbox(left,bg=PANEL,fg=FG,selectbackground=ACCENT,exportselection=False,font=('Sans',10)); self.yt_list.pack(side='left',fill='both',expand=True); sb=ttk.Scrollbar(left,command=self.yt_list.yview); sb.pack(side='right',fill='y'); self.yt_list.configure(yscrollcommand=lambda a,b:(sb.set(a,b),self.youtube_scroll(a,b)))
        self.yt_list.bind('<Double-1>',lambda e:self.youtube_play()); self.yt_list.bind('<Return>',lambda e:(self.youtube_play(),'break')[1])
        self.yt_screen=tk.Frame(right,bg='black',width=320,height=220); self.yt_screen.pack(fill='both',expand=True)
        dock=tk.Frame(right,bg=BAR); dock.pack(fill='x')
        for label,cmd in [('▶',self.youtube_play),('⏯',lambda:self.send(['cycle','pause'])),('−',lambda:self.send(['add','volume',-5])),('+',lambda:self.send(['add','volume',5])),('⏭',self.youtube_next),('⛶',self.youtube_fullscreen),('■',self.youtube_stop)]: self.dock_button(dock,label,label,cmd).pack(side='left',expand=True,fill='x')
        self.youtube_search()
    def youtube_topic(self,q):
        # Keep the real Unicode search term separate from its visual RTL rendering.
        self.yt_topic=q; self.yt_query.set(''); self.youtube_search()
    def youtube_scroll(self,a,b):
        if not self.yt_page or self.yt_busy or self.yt_done or len(self.yt_rows)<6: return
        if float(b)>=.90: self.root.after_idle(self.youtube_more)
    def youtube_more(self):
        if not self.yt_page or self.yt_busy or self.yt_done or self.yt_offset>=120: return
        self.youtube_search(True)
    def youtube_next(self):
        sel=self.yt_list.curselection(); i=sel[0]+1 if sel else 0
        if i>=len(self.yt_rows): self.youtube_more(); return
        self.yt_list.selection_clear(0,'end'); self.yt_list.selection_set(i); self.yt_list.see(i); self.youtube_play()
    def youtube_fullscreen(self):
        if not self.yt_page: return
        self.yt_full=not self.yt_full
        if self.yt_full:
            self.top.pack_forget()
            for w in (self.yt_bar,self.yt_label,self.yt_querybar,self.yt_topics): w.pack_forget()
            self.yt_area.forget(self.yt_left)
        else:
            self.top.pack(fill='x',padx=12,pady=8,before=self.yt_frame)
            for w in (self.yt_bar,self.yt_label,self.yt_querybar,self.yt_topics): w.pack(fill='x',pady=3,before=self.yt_area)
            self.yt_area.add(self.yt_left,before=self.yt_right,minsize=160,width=310)
        self.root.attributes('-fullscreen',self.yt_full)
    def youtube_search(self,more=False):
        if not self.yt_page: return
        exe=shutil.which('yt-dlp')
        if not exe: self.yt_note.set(rtl('أداة yt-dlp غير مثبتة')); return
        if more and (self.yt_busy or self.yt_done): return
        self.yt_cancel.set(); self.yt_cancel=threading.Event(); cancel=self.yt_cancel
        if not more:
            self.yt_offset=0; self.yt_done=False; self.yt_rows=[]; self.yt_list.delete(0,'end')
            self.yt_last_query=self.yt_query.get().strip() or self.yt_topic
        offset=self.yt_offset; count=12; query=self.yt_last_query; kids=self.yt_kids
        term=query or ('كرتون أطفال أناشيد بالعربي' if kids else 'فيديوهات عربية متنوعة')
        self.yt_serial+=1; serial=self.yt_serial; self.yt_busy=True
        self.yt_note.set(rtl('جار البحث وفحص الفيديوهات...'))
        known={v for v,t in self.yt_rows}|self.yt_failed
        verified=dict(self.yt_verified)
        def worker():
            candidates=[]; errors=[]; seen=set(known)
            try:
                source='ytsearch'+str(offset+count)+':'+term
                args=[exe,'--flat-playlist','--dump-json','--skip-download','--playlist-start',str(offset+1),'--playlist-end',str(offset+count),'--no-warnings','--',source]
                output=subprocess.run(args,capture_output=True,text=True,encoding='utf-8',errors='replace',timeout=40)
                for line in output.stdout.splitlines():
                    try: e=json.loads(line)
                    except ValueError: continue
                    if not isinstance(e,dict): continue
                    vid=e.get('id') or ''; title=e.get('title') or ''
                    if not re.fullmatch(r'[A-Za-z0-9_-]{11}',vid) or not title or vid in seen: continue
                    if e.get('live_status') in ('is_live','is_upcoming') or e.get('availability') in ('private','subscriber_only','premium_only','needs_auth'): continue
                    candidates.append((vid,title)); seen.add(vid)
                candidates.sort(key=lambda row:not bool(re.search(r'[\u0600-\u06ff]',row[1])))
                fmt='best[height<=360][vcodec^=avc1]/bestvideo[height<=360][vcodec^=avc1]+bestaudio/best[height<=360]/bestvideo[height<=360]+bestaudio'
                accepted=0
                for vid,title in candidates:
                    if cancel.is_set(): return
                    ok=verified.get(vid)
                    if ok is None:
                        try:
                            check=subprocess.run([exe,'--no-playlist','--skip-download','--no-warnings','-f',fmt,'--get-url','--','https://www.youtube.com/watch?v='+vid],capture_output=True,text=True,encoding='utf-8',errors='replace',timeout=22)
                            ok=check.returncode==0 and any(line.startswith(('https://','http://')) for line in check.stdout.splitlines())
                        except (OSError,subprocess.SubprocessError): ok=False
                    if cancel.is_set(): return
                    if ok: accepted+=1
                    self.events.put(('yt_verified',(serial,vid,title,ok)))
                error=(output.stderr.strip().splitlines() or [''])[ -1][:180] if output.returncode and not candidates else ''
                self.events.put(('yt_results',(serial,[],error,offset,len(candidates),accepted)))
            except (OSError,ValueError,subprocess.SubprocessError) as exc:
                self.events.put(('yt_results',(serial,[],str(exc)[:180],offset,0,0)))
        threading.Thread(target=worker,daemon=True).start()
    def youtube_verified(self,result):
        serial,vid,title,ok=result
        if not self.yt_page or serial!=self.yt_serial: return
        if not ok: return
        self.yt_verified[vid]=True
        if vid in self.yt_failed or any(v==vid for v,t in self.yt_rows): return
        self.yt_rows.append((vid,title)); self.yt_list.insert('end',rtl('▶ '+title))
        if not self.yt_list.curselection(): self.yt_list.selection_set(0)
        self.yt_note.set(rtl('تم العثور على '+str(len(self.yt_rows))+' فيديو • يستمر الفحص'))
    def youtube_results(self,result):
        serial,rows,error,offset,candidates,accepted=result
        if not self.yt_page or serial!=self.yt_serial: return
        self.yt_busy=False; self.yt_offset=offset+12
        self.yt_done=bool(error or candidates==0 or self.yt_offset>=120)
        if not self.yt_rows and not self.yt_done and self.yt_offset<36:
            self.root.after(100,self.youtube_more); return
        if self.yt_rows:
            self.yt_note.set(rtl('اختر فيديو • المزيد ('+str(len(self.yt_rows))+')'))
        else:
            self.yt_note.set(error or rtl('لم يتم العثور على فيديو متاح بجودة 360 أو أقل؛ جرّب بحثا آخر أو المزيد'))
    def youtube_play(self):
        if not self.yt_page or not self.yt_list.curselection(): return
        exe=shutil.which('yt-dlp')
        if not exe: return
        i=self.yt_list.curselection()[0]
        if i>=len(self.yt_rows): return
        vid,title=self.yt_rows[i]; self.yt_last_title=title; self.yt_attempt=0; self.youtube_stop(); self.stop(); self.root.update_idletasks()
        self.youtube_launch(vid,title)
    def youtube_launch(self,vid,title):
        quality=self.yt_qvar.get(); quality=quality if quality in ('144','240','360') else '360'; self.yt_quality=quality
        cap=int(quality)
        if self.yt_attempt: cap=min(cap,240 if self.yt_attempt==1 else 144)
        q=str(cap)
        fmt='best[height<='+q+'][vcodec^=avc1]/bestvideo[height<='+q+'][vcodec^=avc1]+bestaudio/best[height<='+q+']/bestvideo[height<='+q+']+bestaudio'
        args=['mpv','--hwdec=auto','--force-window=yes','--ytdl=yes','--script='+str(self.lua),'--input-ipc-server='+str(self.ipc),'--wid='+str(self.yt_screen.winfo_id()),'--','ytdl://https://www.youtube.com/watch?v='+vid]
        if fmt: args.insert(1,'--ytdl-format='+fmt)
        try:
            with (BASE/'youtube.log').open('w',encoding='utf-8') as log:
                self.player=subprocess.Popen(args,stdout=log,stderr=subprocess.STDOUT,start_new_session=True)
            self.yt_note.set(rtl(title)); self.yt_active=(vid,title); self.root.after(2500,lambda p=self.player:self.youtube_check(p))
        except OSError: self.yt_note.set(rtl('تعذر تشغيل الفيديو'))
    def youtube_check(self,p):
        if not self.yt_page or self.player is not p: return
        if p.poll() is not None:
            code=p.returncode; self.end_player()
            if code and self.yt_attempt<2:
                self.yt_attempt+=1; self.ipc.unlink(missing_ok=True); self.youtube_launch(*self.yt_active); return
            if code:
                self.yt_failed.add(self.yt_active[0])
                for i,(vid,title) in enumerate(self.yt_rows):
                    if vid==self.yt_active[0]: self.yt_rows.pop(i); self.yt_list.delete(i); break
                try:
                    lines=(BASE/'youtube.log').read_text(errors='replace').splitlines(); errors=[x for x in lines if 'error' in x.lower() or 'failed' in x.lower()]; self.yt_note.set((errors[-1] if errors else 'MPV exit '+str(code))[:220])
                except OSError: self.yt_note.set('MPV exit '+str(code))
            else: self.yt_note.set(rtl('انتهى الفيديو • اختر الفيديو التالي'))
            if len(self.yt_rows)<8 and not self.yt_done: self.youtube_more()
        else: self.root.after(2500,lambda:self.youtube_check(p))
    def youtube_stop(self):
        if self.yt_page: self.end_player(); self.ipc.unlink(missing_ok=True)
    def leave_youtube(self):
        if not self.yt_page: return
        if self.yt_full: self.youtube_fullscreen()
        self.yt_cancel.set(); self.youtube_stop(); self.yt_serial+=1; self.yt_page=False; self.yt_frame.destroy()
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
                if typ=='yt_results': self.youtube_results(val)
                elif typ=='yt_verified': self.youtube_verified(val)
                elif typ=='update_ready': self.updating=False; self.apply_update(val)
                elif typ=='update_error': self.updating=False; messagebox.showerror('Turk Live Lite',rtl('تعذر تحديث التطبيق: '+str(val)))
                elif typ=='progress': self.status.set(rtl(f'استيراد {val:,} عنصر'))
                elif typ=='done': self.busy=False; self.loadgroups(); self.reset(); self.status.set(rtl(f'تم استيراد {val:,} عنصر'))
                else: self.busy=False; self.status.set(rtl('فشل الاستيراد؛ القائمة القديمة محفوظة')); messagebox.showerror('Turk Live Lite',rtl('تعذر تحميل القائمة: '+str(val)))
        except queue.Empty: pass
        self.root.after(150,self.poll)
    def switch(self,k): self.leave_youtube(); self.leave_home(); self.kind.set(k); self.loadgroups(); self.reset(); self.tree.configure(displaycolumns=('name',) if k=='المفضلة' and self.grid_favorites else ('name','group'))
    def loadgroups(self):
        k=self.kind.get()
        if k=='المفضلة': sql='SELECT DISTINCT grp FROM channels WHERE url IN (SELECT url FROM favorites) ORDER BY grp'; args=()
        elif k=='الأخيرة': sql='SELECT DISTINCT grp FROM channels WHERE url IN (SELECT url FROM history) ORDER BY grp'; args=()
        else: sql='SELECT DISTINCT grp FROM channels WHERE kind=? ORDER BY grp'; args=(k,)
        groups=[r[0] for r in self.db.execute(sql,args)]; ranks=dict(self.db.execute('SELECT grp,position FROM group_order WHERE kind=?',(k,))); groups.sort(key=lambda g:(ranks.get(g,1000000),g.casefold())); hidden={r[0] for r in self.db.execute('SELECT grp FROM hidden_groups WHERE kind=?',(k,))}; self.groups=['الكل']+[g for g in groups if g not in hidden]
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
        if k not in ('المفضلة','الأخيرة') or (self.global_search and self.search.get().strip()): where.append('NOT EXISTS (SELECT 1 FROM hidden_groups h WHERE h.grp=channels.grp AND h.kind=channels.kind)')
        where.append('NOT EXISTS (SELECT 1 FROM hidden_groups h WHERE h.grp=channels.grp AND h.kind=?)'); args.append(k)
        for word in self.search.get().split(): where.append('name LIKE ?'); args.append('%'+word+'%')
        order='(SELECT seen FROM history WHERE history.url=channels.url) DESC,id' if k=='الأخيرة' and not self.global_search else 'id'
        if k=='المسلسلات' and not self.global_search: order='name COLLATE NOCASE,id'
        self.rows=self.db.execute('SELECT id,name,grp,url FROM channels WHERE '+(' AND '.join(where) or '1')+' ORDER BY '+order+' LIMIT ? OFFSET ?',args+[PAGE,self.offset]).fetchall()
        self.tree.delete(*self.tree.get_children())
        locked={r[0] for r in self.db.execute('SELECT url FROM locked_channels')};
        self.tree.tag_configure('even',background='#233444'); self.tree.tag_configure('odd',background='#1b2939')
        for i,(_,name,g,u) in enumerate(self.rows): self.tree.insert('','end',iid=str(i),values=(('🔒 ' if u in locked else '')+rtl(name),rtl(g)),tags=('even' if i%2==0 else 'odd',))
        self.sync_content_view()
        if not self.busy: self.status.set(rtl(f'{self.offset+1 if self.rows else 0}–{self.offset+len(self.rows)} | {k}'))
    def toggle_content_view(self):
        self.content_cards=not self.content_cards; self.save_prefs(); self.sync_content_view()
    def sync_content_view(self):
        cards=self.content_cards and self.kind.get() in ('الأفلام','المسلسلات')
        if self.kind.get() in ('الأفلام','المسلسلات'):
            if not self.viewbar.winfo_manager(): self.viewbar.pack(side='top',fill='x',before=self.tree if self.tree.winfo_manager() else self.cardview)
        else: self.viewbar.pack_forget()
        if cards:
            self.tree.pack_forget(); self.tree_scroll.pack_forget()
            if not self.cardview.winfo_manager():
                self.cardscroll.pack(side='right',fill='y'); self.cardview.pack(side='left',fill='both',expand=True)
            if self.rows and not self.tree.selection(): self.tree.selection_set('0')
            self.render_content(); self.cardview.yview_moveto(0)
        else:
            self.cardview.pack_forget(); self.cardscroll.pack_forget()
            if not self.tree.winfo_manager():
                self.tree.pack(side='left',fill='both',expand=True); self.tree_scroll.pack(side='right',fill='y')
    def render_content(self):
        cv=self.cardview; cv.delete('all'); w=cv.winfo_width()
        if w<40: return
        cols=2 if w>=210 else 1; cw=w/cols; ch=76; self.cardcols=cols
        selected=self.tree.selection(); sel=int(selected[0]) if selected else -1
        for i,(_,name,g,u) in enumerate(self.rows):
            x=(i%cols)*cw+4; y=(i//cols)*ch+4; X=x+cw-8; Y=y+ch-8
            hot=i==sel; color='#2c5263' if hot else '#283847'
            self.rounded(cv,x,y,X,Y,9,fill=color,outline='#65d9df' if hot else '#4b6471',width=2 if hot else 1,tags=('item'+str(i),))
            cv.create_line(x+9,y+5,X-9,y+5,fill='#7896a1',tags=('item'+str(i),))
            self.draw_glyph(cv,'series' if category(g,u)=='المسلسلات' else 'film',(x+X)/2,y+21,12,'#bde4ed')
            label=name if len(name)<=25 else name[:24]+'…'
            cv.create_text((x+X)/2,y+51,text=rtl(label),width=max(20,int(cw-15)),fill=FG,font=('Sans',9),tags=('item'+str(i),))
        cv.configure(scrollregion=(0,0,w,((len(self.rows)+cols-1)//cols)*ch))
    def card_click(self,event):
        cols=getattr(self,'cardcols',1); w=max(1,self.cardview.winfo_width())
        i=int(self.cardview.canvasy(event.y)//76)*cols+min(cols-1,int(event.x/(w/cols)))
        if 0<=i<len(self.rows):
            self.tree.selection_set(str(i)); self.tree.focus(str(i)); self.cardview.focus_set(); self.render_content()
    def card_step(self,delta):
        if self.rows:
            sel=self.tree.selection(); i=int(sel[0]) if sel else 0
            if getattr(self,'cardcols',2)==1 and abs(delta)==2: delta//=2
            i=max(0,min(len(self.rows)-1,i+delta)); self.tree.selection_set(str(i)); self.render_content()
            self.cardview.yview_moveto(max(0,(i//getattr(self,'cardcols',1)*76-76)/max(1,((len(self.rows)+getattr(self,'cardcols',1)-1)//getattr(self,'cardcols',1))*76)))
        return 'break'
    def card_context(self,event):
        self.card_click(event)
        if not self.selected(): return
        menu=tk.Menu(self.root,tearoff=0); menu.add_command(label=rtl('تشغيل'),command=self.play); menu.add_command(label=rtl('المفضلة'),command=self.favorite); menu.add_command(label=rtl('قفل / فتح القناة'),command=self.lock_selected)
        try: menu.tk_popup(event.x_root,event.y_root)
        finally: menu.grab_release()
    def selected(self):
        s=self.tree.selection(); return self.rows[int(s[0])] if s else None
    def send(self,cmd):
        try:
            with socket.socket(socket.AF_UNIX,socket.SOCK_STREAM) as s:
                s.settimeout(.15); s.connect(str(self.ipc)); s.sendall((json.dumps({'command':cmd})+'\n').encode())
            return True
        except OSError: return False
    def end_player(self):
        p=self.player
        if p and p.poll() is None:
            try: os.killpg(p.pid,signal.SIGTERM)
            except ProcessLookupError: pass
            try: p.wait(timeout=.6)
            except subprocess.TimeoutExpired:
                try: os.killpg(p.pid,signal.SIGKILL)
                except ProcessLookupError: pass
                p.wait()
        self.player=None
    def stop(self):
        self.approved_url=None
        self.manual_stop=True
        if self.retryjob: self.root.after_cancel(self.retryjob); self.retryjob=None
        self.save_position()
        self.end_player()
        self.player=None; self.ipc.unlink(missing_ok=True); self.playing=None; self.now.set('Turk Live Lite'); self.quality.set(''); self.seekbar.pack_forget(); self.timelabel.pack_forget()
    def close(self):
        self.leave_youtube(); self.closing=True; self.stop(); self.db.close(); self.keyfile.unlink(missing_ok=True); self.lua.unlink(missing_ok=True); self.root.destroy()
    def back(self):
        if self.yt_page:
            if self.yt_full: self.youtube_fullscreen()
            else: self.show_home()
            return
        if self.full: self.fullscreen()
        elif self.on_home: return
        elif self.playing: self.stop()
        else: self.show_home()
    def fullscreen(self):
        if self.on_home: return
        if self.external:
            self.send(['cycle','fullscreen']); return
        self.full=not self.full
        if self.full:
            self.set_lists(False); self.top.pack_forget(); self.nav.pack_forget(); self.foot.pack_forget(); self.reveal()
        else:
            if self.hidejob: self.root.after_cancel(self.hidejob); self.hidejob=None
            self.reveal(); self.foot.pack(fill='x',padx=12,pady=(0,8))
            self.top.pack(fill='x',padx=12,pady=8,before=self.body); self.nav.pack(fill='x',padx=12,before=self.body)
            self.set_lists(True)
        self.root.attributes('-fullscreen',self.full)
    def toggle_external(self):
        if self.full: self.fullscreen()
        r=self.playing; self.stop(); self.external=not self.external
        self.now.set(rtl('نافذة مستقلة' if self.external else 'مشغل مدمج'))
        if r: self.start(r)
    def start(self,r):
        if self.starting or self.closing: return
        self.starting=True
        try: self.start_one(r)
        finally: self.starting=False
    def start_one(self,r):
        self.leave_youtube()
        if not self.allow_channel(r[3]): return
        if self.playing and self.playing[3]==r[3] and self.player and self.player.poll() is None: return
        self.leave_home()
        self.save_position()
        if self.player and self.player.poll() is None and self.send(['loadfile',r[3],'replace']):
            self.send(['set_property','pause',False])
        else:
            self.stop(); self.root.update_idletasks()
            args=['mpv','--hwdec=auto','--force-window=yes','--no-terminal','--input-ipc-server='+str(self.ipc),'--script='+str(self.lua)]
            rate=QUALITY_MODES.get(self.quality_mode)
            if rate is not None: args+=['--hls-bitrate='+rate]
            if not self.external and os.environ.get('DISPLAY'): args+=['--wid='+str(self.screen.winfo_id())]
            try: self.player=subprocess.Popen(args+['--',r[3]],stdout=subprocess.DEVNULL,stderr=subprocess.DEVNULL,start_new_session=True,preexec_fn=None)
            except OSError: messagebox.showerror('Turk Live Lite',rtl('تعذر تشغيل MPV')); return
        self.playing=r; self.approved_url=r[3] if self.db.execute('SELECT 1 FROM locked_channels WHERE url=?',(r[3],)).fetchone() else None; self.now.set(rtl(r[1])); self.manual_stop=False; self.started=time.monotonic(); self.last_position=0; self.last_duration=0; self.last_saved=0; self.reconnect_count=0; self.reveal(); self.record_history(r)
        try: (BASE/'last.txt').write_text(r[3]); os.chmod(BASE/'last.txt',0o600)
        except OSError: pass
    def play(self):
        r=self.selected()
        if r: self.start(r)
    def zap(self,n):
        if self.on_home or not self.rows: return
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
        for i,(key,action) in enumerate([('UP','prev'),('DOWN','next'),('PGUP','prev'),('PGDWN','next'),('LEFT','minus'),('RIGHT','plus'),('ENTER','enter'),('ESC','back'),('f','full'),('F2','lists'),('MOUSE_MOVE','motion')]):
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
        if self.on_home: return
        if isinstance(event.widget,(tk.Entry,ttk.Entry,tk.Listbox,ttk.Treeview)) and not self.full: return
        self.action(action); return 'break'
    def action(self,action):
        if self.yt_page:
            if action=='back': self.back()
            elif action in ('full','enter'): self.youtube_fullscreen()
            elif action=='minus': self.send(['add','volume',-5])
            elif action=='plus': self.send(['add','volume',5])
            return
        if self.on_home: return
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
        elif action=='lists': self.toggle_lists()
        elif action=='motion' and self.full: self.reveal()
    def reveal(self):
        if self.hidejob: self.root.after_cancel(self.hidejob); self.hidejob=None
        if not self.nowlabel.winfo_manager(): self.nowlabel.pack(fill='x',pady=1,before=self.screen)
        if not self.qualitylabel.winfo_manager(): self.qualitylabel.pack(fill='x',before=self.screen)
        if not self.dock.winfo_manager(): self.dock.pack(fill='x',padx=2,pady=2)
        if self.full: self.hidejob=self.root.after(5000,self.hide_controls)
    def hide_controls(self):
        self.hidejob=None
        if self.full:
            self.dock.pack_forget(); self.nowlabel.pack_forget(); self.qualitylabel.pack_forget()
    def dock_button(self,parent,glyph,label,cmd):
        b=tk.Button(parent,text=glyph,command=cmd,bg=BAR,fg=FG,activebackground=BAR_HOVER,activeforeground=BAR_ACCENT,relief='flat',borderwidth=0,highlightthickness=0,font=('Sans',10),padx=2,pady=1,takefocus=True)
        def enter(e):
            b.configure(fg=BAR_ACCENT); self.status.set(rtl(label))
        b.bind('<Enter>',enter); b.bind('<Leave>',lambda e:b.configure(fg=FG))
        return b
    def quality_settings(self):
        dlg=tk.Toplevel(self.root); dlg.title('Stream quality'); dlg.configure(bg=BG); dlg.transient(self.root)
        choices=[('auto','تلقائي / إعداد المشغل'),('low','أقل جودة متاحة'),('medium','اقتصادي - 1.8 Mbps'),('hd','متوازن - 3.5 Mbps'),('high','أعلى جودة متاحة')]
        v=tk.StringVar(value=self.quality_mode)
        tk.Label(dlg,text=rtl('اختيار جودة HLS المتاحة من السيرفر'),bg=BG,fg=FG).pack(padx=12,pady=8)
        for key,label in choices:
            tk.Radiobutton(dlg,text=rtl(label),variable=v,value=key,bg=BG,fg=FG,selectcolor=PANEL,activebackground=BG,activeforeground=FG).pack(anchor='e',padx=12,pady=3)
        tk.Label(dlg,text=rtl('لا تتغير الجودة إذا كان المصدر يوفر بثا واحدا فقط'),bg=BG,fg=MUTED,wraplength=330).pack(padx=12,pady=6)
        def apply():
            new=v.get(); dlg.destroy()
            if new==self.quality_mode: return
            self.quality_mode=new; self.save_prefs()
            if self.playing:
                row=self.playing; self.save_position()
                # Restart MPV so the selection applies before opening the HLS demuxer.
                self.end_player(); self.start(row)
            self.status.set(rtl('تم حفظ تفضيل جودة البث'))
        self.button(dlg,'تطبيق',apply).pack(fill='x',padx=12,pady=6)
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
        for label,cmd in [('تحديث التطبيق',self.update_app),('الرجوع للإصدار السابق',self.rollback_lite),('إنشاء اختصار',self.shortcut),('آخر قناة',self.resume_last),('إضافة اشتراك',self.source),('تحديث القوائم',self.refresh),('الاشتراكات المحفوظة',self.accounts),('إعدادات التشغيل',self.playback_settings),('مؤقت النوم',self.sleep_timer),('تنظيف الكاش',self.clean_cache),('جودة البث',self.quality_settings),('حالة الاشتراك',self.subscription_info),('ترتيب الفئات',self.sort_groups),('الفئات المخفية',self.manage_hidden),('تغيير رمز القفل',self.change_pin)]:
            self.button(dlg,label,lambda cmd=cmd:(dlg.destroy(),cmd())).pack(fill='x',padx=15,pady=5)
    def shortcut(self):
        try:
            target=Path.home()/'lite.py'
            current=Path(__file__).resolve()
            if current!=target.resolve():
                if target.exists(): shutil.copy2(target,BASE/'previous-shortcut.py')
                shutil.copy2(current,target)
            dest=Path.home()/'.local/share/applications/turk-live.desktop'; dest.parent.mkdir(parents=True,exist_ok=True)
            dest.write_text('[Desktop Entry]\nName=Turk Live Lite\nExec=python3 "'+str(target)+'"\nIcon='+str(self.logo_path or 'video-display')+'\nType=Application\nTerminal=false\nCategories=AudioVideo;\n')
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
            self.leave_youtube(); self.stop(); self.closing=True
            self.root.destroy()
            os.execv(sys.executable,[sys.executable,str(target)])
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
        self.configfile.write_text(json.dumps({'auto_next':self.auto_next,'auto_retry':self.auto_retry,'grid':self.grid_favorites,'quality_mode':self.quality_mode,'content_cards':self.content_cards}))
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
            if self.closing or self.starting: return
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
        menu=tk.Menu(self.root,tearoff=0); menu.add_command(label=rtl('تشغيل'),command=self.play); menu.add_command(label=rtl('المفضلة'),command=self.favorite); menu.add_command(label=rtl('قفل / فتح القناة'),command=self.lock_selected); menu.tk_popup(event.x_root,event.y_root)
    def set_lists(self,visible):
        panes=set(str(x) for x in self.body.panes())
        if visible:
            if str(self.left) not in panes: self.body.add(self.left,before=self.video,width=175,minsize=100)
            if str(self.right) not in panes: self.body.add(self.right,before=self.video,width=290,minsize=150)
        else:
            for w in (self.left,self.right):
                if str(w) in panes: self.body.forget(w)
        self.lists_hidden=not visible
    def toggle_lists(self):
        if self.on_home: return
        self.set_lists(self.lists_hidden); self.reveal()
    def group_menu(self,event):
        if not self.groups: return
        i=self.groupbox.nearest(event.y)
        menu=tk.Menu(self.root,tearoff=0)
        if 0<i<len(self.groups):
            g=self.groups[i]; self.groupbox.selection_clear(0,'end'); self.groupbox.selection_set(i); self.reset()
            menu.add_command(label=rtl('نقل للأعلى'),command=lambda:self.move_group(g,-1))
            menu.add_command(label=rtl('نقل للأسفل'),command=lambda:self.move_group(g,1))
            menu.add_command(label=rtl('نقل إلى البداية'),command=lambda:self.move_group(g,-len(self.groups)))
            menu.add_separator()
            menu.add_command(label=rtl('إخفاء التصنيف'),command=lambda:self.hide_group(g))
        menu.add_command(label=rtl('ترتيب الفئات'),command=self.sort_groups)
        menu.add_command(label=rtl('الفئات المخفية'),command=self.manage_hidden)
        try: menu.tk_popup(event.x_root,event.y_root)
        finally: menu.grab_release()
    def move_group(self,g,delta):
        groups=list(self.groups[1:])
        if g not in groups: return
        i=groups.index(g); groups.pop(i); j=max(0,min(len(groups),i+delta)); groups.insert(j,g)
        k=self.kind.get()
        self.db.executemany('INSERT OR REPLACE INTO group_order VALUES(?,?,?)',[(k,name,n) for n,name in enumerate(groups)])
        self.db.commit(); self.loadgroups()
        if g in self.groups:
            self.groupbox.selection_clear(0,'end'); self.groupbox.selection_set(self.groups.index(g)); self.groupbox.see(self.groups.index(g))
        self.reset()
    def hide_group(self,g):
        if not messagebox.askyesno('Turk Live Lite',rtl('إخفاء التصنيف: '+g+'؟')): return
        self.db.execute('INSERT OR IGNORE INTO hidden_groups VALUES(?,?)',(self.kind.get(),g)); self.db.commit(); self.loadgroups(); self.reset()
    def manage_hidden(self):
        dlg=tk.Toplevel(self.root); dlg.title('Hidden categories'); dlg.configure(bg=BG); dlg.transient(self.root)
        box=tk.Listbox(dlg,bg=PANEL,fg=FG,width=48,height=12,exportselection=False); box.pack(fill='both',expand=True,padx=10,pady=10)
        rows=[]
        def draw():
            rows[:]=list(self.db.execute('SELECT kind,grp FROM hidden_groups ORDER BY kind,grp'))
            box.delete(0,'end')
            for kind,g in rows: box.insert('end',rtl(kind+' | '+g))
            if rows: box.selection_set(0)
        def restore():
            sel=box.curselection()
            if not sel: return
            self.db.execute('DELETE FROM hidden_groups WHERE kind=? AND grp=?',rows[sel[0]]); self.db.commit(); draw(); self.loadgroups(); self.reset()
        def restore_all():
            if not messagebox.askyesno('Turk Live Lite',rtl('إظهار جميع التصنيفات؟'),parent=dlg): return
            self.db.execute('DELETE FROM hidden_groups'); self.db.commit(); draw(); self.loadgroups(); self.reset()
        self.button(dlg,'إظهار المحدد',restore).pack(fill='x',padx=10,pady=3)
        self.button(dlg,'إظهار الكل',restore_all).pack(fill='x',padx=10,pady=3)
        self.button(dlg,'إغلاق',dlg.destroy).pack(fill='x',padx=10,pady=3)
        draw()
    def sort_groups(self):
        k=self.kind.get(); dlg=tk.Toplevel(self.root); dlg.title('Group order'); dlg.configure(bg=BG); dlg.transient(self.root)
        groups=list(self.groups[1:]); box=tk.Listbox(dlg,bg=PANEL,fg=FG,width=42,height=14,exportselection=False); box.pack(fill='both',expand=True,padx=8,pady=8)
        def draw(i=0):
            box.delete(0,'end'); box.insert('end',*[rtl(x) for x in groups])
            if groups: box.selection_set(max(0,min(i,len(groups)-1))); box.see(max(0,min(i,len(groups)-1)))
        def move(n):
            sel=box.curselection()
            if not sel: return
            i=sel[0]; j=i+n
            if 0<=j<len(groups): groups[i],groups[j]=groups[j],groups[i]; draw(j)
        def save():
            self.db.execute('DELETE FROM group_order WHERE kind=?',(k,))
            self.db.executemany('INSERT INTO group_order VALUES(?,?,?)',[(k,g,i) for i,g in enumerate(groups)]); self.db.commit(); dlg.destroy(); self.loadgroups(); self.reset()
        def alphabet(reverse=False):
            groups.sort(key=str.casefold,reverse=reverse); draw()
        row=tk.Frame(dlg,bg=BG); row.pack(fill='x')
        for label,cmd in [('↑',lambda:move(-1)),('↓',lambda:move(1)),('A–Z',alphabet),('Z–A',lambda:alphabet(True)),('حفظ',save)]: self.button(row,label,cmd).pack(side='left',expand=True,fill='x')
        draw()
    def pin_digest(self,pin,salt):
        return hashlib.pbkdf2_hmac('sha256',pin.encode(),bytes.fromhex(salt),120000).hex()
    def verify_pin(self,create=False):
        path=BASE/'channel-pin.json'
        if not path.exists():
            if not create: return False
            pin=simpledialog.askstring('PIN',rtl('اختر رمز قفل من 4 إلى 8 أرقام'),show='*',parent=self.root)
            if not pin or not pin.isascii() or not pin.isdigit() or not 4<=len(pin)<=8: return False
            confirm=simpledialog.askstring('PIN',rtl('أعد إدخال الرمز'),show='*',parent=self.root)
            if confirm!=pin: messagebox.showerror('PIN',rtl('الرمزان غير متطابقين')); return False
            salt=os.urandom(16).hex(); path.write_text(json.dumps({'salt':salt,'hash':self.pin_digest(pin,salt)})); os.chmod(path,0o600); return True
        pin=simpledialog.askstring('PIN',rtl('أدخل رمز القفل'),show='*',parent=self.root)
        if pin is None: return False
        try:
            data=json.loads(path.read_text()); valid=hmac.compare_digest(self.pin_digest(pin,data['salt']),data['hash'])
        except (OSError,ValueError,KeyError): valid=False
        if not valid: messagebox.showerror('PIN',rtl('رمز غير صحيح'))
        return valid
    def change_pin(self):
        path=BASE/'channel-pin.json'
        if not path.exists(): self.verify_pin(True); return
        if not self.verify_pin(): return
        pin=simpledialog.askstring('PIN',rtl('الرمز الجديد من 4 إلى 8 أرقام'),show='*',parent=self.root)
        if not pin or not pin.isascii() or not pin.isdigit() or not 4<=len(pin)<=8: return
        if simpledialog.askstring('PIN',rtl('أعد إدخال الرمز'),show='*',parent=self.root)!=pin: return
        salt=os.urandom(16).hex(); path.write_text(json.dumps({'salt':salt,'hash':self.pin_digest(pin,salt)})); os.chmod(path,0o600)
    def allow_channel(self,url):
        if self.playing and self.playing[3]==url and self.approved_url==url: return True
        locked=self.db.execute('SELECT 1 FROM locked_channels WHERE url=?',(url,)).fetchone()
        if locked and not self.verify_pin(): return False
        self.approved_url=url if locked else None
        return True
    def lock_selected(self):
        r=self.selected()
        if not r or not self.verify_pin(True): return
        if self.db.execute('SELECT 1 FROM locked_channels WHERE url=?',(r[3],)).fetchone():
            self.db.execute('DELETE FROM locked_channels WHERE url=?',(r[3],))
        else:
            self.db.execute('INSERT INTO locked_channels VALUES(?)',(r[3],))
            if self.playing and self.playing[3]==r[3]: self.stop()
        self.approved_url=None; self.db.commit(); self.show()
    def favorite(self):
        r=self.selected()
        if not r: return
        if self.db.execute('SELECT 1 FROM favorites WHERE url=?',(r[3],)).fetchone(): self.db.execute('DELETE FROM favorites WHERE url=?',(r[3],)); self.status.set(rtl('تمت الإزالة من المفضلة'))
        else: self.db.execute('INSERT INTO favorites VALUES(?)',(r[3],)); self.status.set(rtl('تمت الإضافة للمفضلة'))
        self.db.commit()
        if self.kind.get()=='المفضلة': self.loadgroups(); self.reset()

if __name__=='__main__':
    instance_lock=open(BASE/'instance.lock','a')
    try: fcntl.flock(instance_lock,fcntl.LOCK_EX|fcntl.LOCK_NB)
    except BlockingIOError:
        root=tk.Tk(); root.withdraw(); messagebox.showinfo('Turk Live Lite',rtl('التطبيق مفتوح بالفعل')); root.destroy(); sys.exit(0)
    root=tk.Tk(); app=App(root)
    try: root.mainloop()
    finally: app.end_player()