import os,json,zipfile,tempfile,shutil,hashlib,base64,tkinter as tk
from tkinter import ttk,filedialog,messagebox
from pathlib import Path
from urllib import request,parse

APP="GSM Play Integrity"
REPO="Abedsoufi/gsm-banner-control"

class App(tk.Tk):
 def __init__(self):
  super().__init__(); self.title(APP); self.geometry("1000x650"); self.configure(bg="#0d1117"); self.work=None; self.src=None
  s=ttk.Style(self); s.theme_use("clam"); s.configure("TFrame",background="#0d1117"); s.configure("TLabel",background="#0d1117",foreground="white",font=("Segoe UI",11)); s.configure("Big.TButton",font=("Segoe UI",12,"bold"),padding=16)
  ttk.Label(self,text=APP,font=("Segoe UI",24,"bold")).pack(pady=20)
  self.info=ttk.Label(self,text="لم يتم فتح إضافة ZIP"); self.info.pack(pady=5)
  f=ttk.Frame(self); f.pack(fill="both",expand=True,padx=30,pady=20)
  buttons=[("فتح إضافة ZIP",self.open_zip),("تغيير Keybox",self.keybox),("الإصدار",self.version),("حماية وبناء ZIP",self.build),("تعديل البانر",self.banner),("نشر تحديث",self.publish),("فحص الإضافة",self.verify),("الإعدادات",self.settings)]
  for i,(t,c) in enumerate(buttons):
   ttk.Button(f,text=t,style="Big.TButton",command=c).grid(row=i//4,column=i%4,sticky="nsew",padx=8,pady=8)
  for i in range(4): f.columnconfigure(i,weight=1)
  for i in range(2): f.rowconfigure(i,weight=1)
 def need(self):
  if not self.work: messagebox.showwarning("تنبيه","افتح إضافة ZIP أولاً"); return False
  return True
 def open_zip(self):
  p=filedialog.askopenfilename(filetypes=[("ZIP","*.zip")])
  if not p:return
  try:
   if self.work: shutil.rmtree(self.work,ignore_errors=True)
   self.work=tempfile.mkdtemp(prefix="gsm_")
   with zipfile.ZipFile(p) as z:
    if z.testzip(): raise ValueError("ZIP تالف")
    z.extractall(self.work)
   if not Path(self.work,"module.prop").exists(): raise ValueError("module.prop غير موجود")
   self.src=p; self.info.config(text=Path(p).name)
  except Exception as e: messagebox.showerror("خطأ",str(e))
 def keybox(self):
  if not self.need():return
  p=filedialog.askopenfilename(filetypes=[("XML","*.xml")])
  if not p:return
  targets=list(Path(self.work).rglob("keybox.xml")); dst=targets[0] if targets else Path(self.work,"keybox.xml"); shutil.copy2(p,dst); messagebox.showinfo("تم","تم تغيير Keybox")
 def props(self):
  d={}; p=Path(self.work,"module.prop")
  for l in p.read_text(errors="ignore").splitlines():
   if "=" in l: k,v=l.split("=",1); d[k]=v
  return d
 def setprop(self,k,v):
  p=Path(self.work,"module.prop"); ls=p.read_text(errors="ignore").splitlines(); out=[]; found=False
  for l in ls:
   if l.startswith(k+"="): out.append(k+"="+v); found=True
   else: out.append(l)
  if not found: out.append(k+"="+v)
  p.write_text("\n".join(out)+"\n",encoding="utf-8")
 def version(self):
  if not self.need():return
  d=self.props(); w=tk.Toplevel(self); w.title("الإصدار"); w.geometry("420x250")
  ttk.Label(w,text="Version").pack(pady=8); a=ttk.Entry(w); a.insert(0,d.get("version","19.8.9").lstrip("vV")); a.pack()
  ttk.Label(w,text="VersionCode").pack(pady=8); b=ttk.Entry(w); b.insert(0,d.get("versionCode","1989")); b.pack()
  def save():
   try:int(b.get())
   except: return messagebox.showerror("خطأ","VersionCode يجب أن يكون رقماً")
   ver=a.get().strip().lstrip("vV"); self.setprop("version",ver); self.setprop("versionCode",b.get().strip()); w.destroy()
  ttk.Button(w,text="حفظ",command=save).pack(pady=20)
 def build(self):
  if not self.need():return
  out=filedialog.asksaveasfilename(defaultextension=".zip",initialfile="Play_Integrity_GSM_protected.zip",filetypes=[("ZIP","*.zip")])
  if not out:return
  m={}
  for p in Path(self.work).rglob("*"):
   if p.is_file() and p.name!="gsm_integrity.json": m[str(p.relative_to(self.work)).replace("\\","/")]=hashlib.sha256(p.read_bytes()).hexdigest()
  Path(self.work,"gsm_integrity.json").write_text(json.dumps({"format":1,"files":m},indent=2))
  with zipfile.ZipFile(out,"w",zipfile.ZIP_DEFLATED,compresslevel=9) as z:
   for p in Path(self.work).rglob("*"):
    if p.is_file(): z.write(p,p.relative_to(self.work))
  with zipfile.ZipFile(out) as z:
   if z.testzip(): return messagebox.showerror("خطأ","فشل فحص ZIP")
  messagebox.showinfo("تم","تم البناء\nSHA-256: "+hashlib.sha256(Path(out).read_bytes()).hexdigest())
 def gh(self,method,url,token,data=None,ctype="application/json"):
  h={"Accept":"application/vnd.github+json","Authorization":"Bearer "+token,"X-GitHub-Api-Version":"2022-11-28","User-Agent":"GSM-Play-Integrity"}
  if data is not None:h["Content-Type"]=ctype
  q=request.Request(url,data=data,headers=h,method=method)
  with request.urlopen(q,timeout=45) as r:
   raw=r.read(); return json.loads(raw) if raw and "json" in r.headers.get("Content-Type","") else raw
 def credentials(self,w):
  ttk.Label(w,text="Repository").pack(); r=ttk.Entry(w,width=50); r.insert(0,REPO); r.pack()
  ttk.Label(w,text="GitHub Token").pack(pady=(10,0)); t=ttk.Entry(w,width=50,show="•"); t.pack(); return r,t
 def banner(self):
  w=tk.Toplevel(self); w.title("Banner"); w.geometry("550x400"); r,t=self.credentials(w); x=tk.Text(w,height=6,width=55); x.pack(pady=12)
  def go():
   try:
    owner,rp=r.get().split("/",1); api=f"https://api.github.com/repos/{owner}/{rp}/contents/status.txt"; cur=self.gh("GET",api,t.get())
    body=x.get("1.0","end").strip()+"\n"; data=json.dumps({"message":"Update GSM banner","content":base64.b64encode(body.encode()).decode(),"sha":cur["sha"],"branch":"main"}).encode(); self.gh("PUT",api,t.get(),data); messagebox.showinfo("تم","تم تحديث البانر")
   except Exception as e:messagebox.showerror("خطأ",str(e))
  ttk.Button(w,text="تحديث",command=go).pack()
 def publish(self):
  w=tk.Toplevel(self); w.title("Publish"); w.geometry("580x540"); r,t=self.credentials(w)
  ttk.Label(w,text="Tag").pack(pady=(10,0)); tag=ttk.Entry(w); tag.insert(0,"19.8.9"); tag.pack()
  ttk.Label(w,text="VersionCode").pack(); code=ttk.Entry(w); code.insert(0,"1989"); code.pack()
  asset=ttk.Entry(w,width=55); asset.pack(pady=10); ttk.Button(w,text="اختيار ZIP",command=lambda: (asset.delete(0,"end"),asset.insert(0,filedialog.askopenfilename(filetypes=[("ZIP","*.zip")])))).pack()
  notes=tk.Text(w,height=4,width=55); notes.pack(pady=10)
  def go():
   try:
    owner,rp=r.get().split("/",1); tok=t.get(); tg=tag.get().strip().lstrip("vV"); zp=Path(asset.get()); vc=int(code.get())
    if not zp.is_file(): raise ValueError("اختر ملف ZIP صحيح")
    with zipfile.ZipFile(zp) as zz:
     try: mp=zz.read("module.prop").decode("utf-8","ignore")
     except KeyError: raise ValueError("module.prop غير موجود داخل ZIP")
    pd={}
    for ln in mp.splitlines():
     if "=" in ln:
      k,v=ln.split("=",1); pd[k]=v
    if pd.get("version","").lstrip("vV") != tg or int(pd.get("versionCode","-1")) != vc: raise ValueError(f"إصدار ZIP لا يطابق النشر: {pd.get('version')} / {pd.get('versionCode')}")
    rel=self.gh("POST",f"https://api.github.com/repos/{owner}/{rp}/releases",tok,json.dumps({"tag_name":tg,"name":f"Play Integrity GSM {tg}","body":notes.get("1.0","end").strip()}).encode())
    self.gh("POST",rel["upload_url"].split("{")[0]+"?name="+parse.quote(zp.name),tok,zp.read_bytes(),"application/zip")
    dl=f"https://github.com/{owner}/{rp}/releases/download/{tg}/{parse.quote(zp.name)}"; api=f"https://api.github.com/repos/{owner}/{rp}/contents/update.json"; cur=self.gh("GET",api,tok)
    upd={"version":tg,"versionCode":vc,"zipUrl":dl,"changelog":f"https://github.com/{owner}/{rp}/releases/tag/{tg}"}
    data=json.dumps({"message":"Update channel to "+tg,"content":base64.b64encode((json.dumps(upd,indent=2)+"\n").encode()).decode(),"sha":cur["sha"],"branch":"main"}).encode(); self.gh("PUT",api,tok,data); messagebox.showinfo("تم","تم النشر")
   except Exception as e:messagebox.showerror("خطأ",str(e))
  ttk.Button(w,text="نشر التحديث",command=go).pack(pady=10)
 def verify(self):
  if not self.need():return
  d=self.props(); kb=bool(list(Path(self.work).rglob("keybox.xml"))); messagebox.showinfo("الفحص",f'Name: {d.get("name","?")}\nVersion: {d.get("version","?")}\nVersionCode: {d.get("versionCode","?")}\nKeybox: {"OK" if kb else "Not found"}')
 def settings(self): messagebox.showinfo("الإعدادات",APP+"\nAegis Labs\nDefault repo: "+REPO+"\nGitHub token is kept only in memory.")

if __name__=="__main__": App().mainloop()

# Build trigger
