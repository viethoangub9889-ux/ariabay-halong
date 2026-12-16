"""Cập nhật data/units.json từ Google Sheet ARIABAY_GHC của CĐT (sheet 'GHC TÒA M', 'GHC TÒA S').
Quy tắc (anh Hoàng): giỏ hàng là MỘT PHẦN quỹ căn -> giữ căn cũ, thêm căn mới, bỏ căn có tên Đại lý (đã bán).
Giá đổi -> KHÔNG tự đổi, ghi vào 'pending' và in ra để hỏi anh Hoàng.
Dùng: python3 scripts/build_units.py ghc.xlsx [YYYY-MM-DD]"""
import json,sys,os,re,openpyxl,datetime
ROOT=os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
DATA=os.path.join(ROOT,'data','units.json')
KIND={'STU':'Studio','STUDIO':'Studio','1PN':'1PN','1PN+1':'1PN+1','1PN+':'1PN+1','2PN':'2PN','3PN':'3PN'}

# View theo mặt căn (anh Hoàng chốt 06/12/2026): tra bảng data/view_axes.json, lập từ mặt bằng CĐT từng nhóm tầng.
_VA=json.load(open(os.path.join(ROOT,'data','view_axes.json'),encoding='utf8'))
_GR=[(5,5,'05'),(6,6,'06'),(7,12,'07'),(14,14,'14'),(15,19,'15'),(21,25,'21'),(26,26,'26'),(27,27,'27'),(28,32,'28'),(33,33,'33'),(34,34,'34'),(35,39,'35')]
def view_of(c):
    t,f,a=c.split('-')
    g='12A' if f=='12A' else next((k for lo,hi,k in _GR if f.isdigit() and lo<=int(f)<=hi),None)
    return _VA.get(t,{}).get(g,{}).get(a,'') if g else ''


# Chấm đỏ trên phối cảnh (img/pc/aria-ho|vinh.webp): nội suy theo vị trí nhãn căn trên mặt bằng + tầng.
_LP=json.load(open(os.path.join(ROOT,'data','label_pos.json'),encoding='utf8'))
_CAL={('ho','M'):(0.88,625,0.31,900,430,770),('ho','S'):(0.66,910,0.15,1140,410,740),('vinh','S'):(0.15,470,0.66,820,225,810),('vinh','M'):(0.34,915,0.86,1340,235,900)}
_SZ={'vinh':(1919,1073),'ho':(1916,1071)}
def loc_of(c,v):
    t,f,a=c.split('-')
    g='12A' if f=='12A' else next((k for lo,hi,k in _GR if f.isdigit() and lo<=int(f)<=hi),None)
    bx=(_LP.get(t,{}).get(g,{}).get(a) or _LP.get(t,{}).get(g,{}).get(a.lstrip('0'))) if g else None
    if not v or not bx: return None
    im='ho' if v=='Hồ nhạc nước' else 'vinh';pa,A,pb,B,y39,y5=_CAL[(im,t)]
    x=A+(bx[0]+bx[2]/2-pa)/(pb-pa)*(B-A);fl=13 if f=='12A' else int(f);y=y5-(fl-5)/34*(y5-y39)
    W,H=_SZ[im];return [round(x/W,4),round(y/H,4),'aria-'+im]

def num(v):
    if v is None or v=='': return None
    if isinstance(v,(int,float)): return float(v)
    s=str(v).strip().replace(' ','')
    if re.match(r'^\d{1,3}([.,]\d{3})+$',s): return float(re.sub(r'[.,]','',s))
    try: return float(s.replace(',','.'))
    except: return None
def main(path,stamp=None):
    db=json.load(open(DATA,encoding='utf8')) if os.path.exists(DATA) else {'units':[],'soldLog':[]}
    units={u['c']:u for u in db['units']}
    wb=openpyxl.load_workbook(path,data_only=True)
    sold=[];added=[];pchg=[];dl={};gio={}
    for name in ('GHC TÒA M','GHC TÒA S'):
        ws=wb[name]
        for r in ws.iter_rows(min_row=2,values_only=True):
            if not r or not r[1]: continue
            c=str(r[1]).strip().upper()
            if not re.match(r'^[MS]-\w+-\w+$',c): continue
            if len(r)>6 and r[6] not in (None,'') and str(r[6]).strip():
                dl[c]=str(r[6]).strip();gio[c]='Giỏ hàng chung (GHC)'
                if c in units: sold.append(c); del units[c]
                elif c not in db.get('soldLog',[]): sold.append(c)
                continue
            p=num(r[5]); a=num(r[3])
            if not p: continue
            p=int(round(p)); k=KIND.get(str(r[2]).strip().upper().replace(' ',''),str(r[2]).strip())
            if c in units:
                if units[c]['p']!=p: pchg.append((c,units[c]['p'],p))
            elif c not in db.get('soldLog',[]):
                units[c]={'c':c,'t':c[0],'f':c.split('-')[1],'k':k,'a':round(a,2) if a else None,'p':p,'v':view_of(c)}
                added.append(c)
    # Giỏ đặc biệt (anh Hoàng 08/12/2026): tính giá giống giỏ thường, gắn nhãn 'Giỏ đặc biệt'. Cột: A mã, B loại, C DT thông thủy, E giá gồm VAT, F đại lý.
    if 'GIỎ ĐẶC BIỆT' in wb.sheetnames:
        for r in wb['GIỎ ĐẶC BIỆT'].iter_rows(min_row=2,values_only=True):
            if not r or not r[0]: continue
            c=str(r[0]).strip().upper()
            if not re.match(r'^[MS]-\w+-\w+$',c): continue
            if len(r)>5 and r[5] not in (None,'') and str(r[5]).strip():
                dl[c]=str(r[5]).strip();gio[c]='Giỏ đặc biệt'
                if c in units: sold.append(c); del units[c]
                continue
            p=num(r[4]); a=num(r[2])
            if not p: continue
            p=int(round(p)); k=KIND.get(str(r[1]).strip().upper().replace(' ',''),str(r[1]).strip())
            if c in units:
                units[c]['g']=1
                if units[c]['p']!=p: pchg.append((c,units[c]['p'],p))
            else:
                units[c]={'c':c,'t':c[0],'f':c.split('-')[1],'k':k,'a':round(a,2) if a else None,'p':p,'v':view_of(c),'g':1}
                added.append(c);gio[c]='Giỏ đặc biệt'
    for u in units.values():
        if not u.get('v'): u['v']=view_of(u['c'])
        if not u.get('loc'):
            l=loc_of(u['c'],u['v'])
            if l: u['loc']=l
    # Tin cho thông báo điện thoại (anh Hoàng 16/12/2026): đại lý nào bán, ở giỏ nào; căn mới thêm (nl=1: thiếu chỉ căn)
    today=stamp or datetime.date.today().isoformat()
    thieu=[(c,'chưa có view/vị trí trên mặt bằng cho căn này' ) for c,u in units.items() if not u.get('loc')]
    nl={c for c,_ in thieu}
    ev=[{'k':'ban','c':c,'dl':dl.get(c,''),'g':gio.get(c,'Giỏ hàng chung (GHC)'),'d':today} for c in dict.fromkeys(sold)]
    ev+=[dict({'k':'them','c':c,'g':gio.get(c,'Giỏ hàng chung (GHC)'),'d':today},**({'nl':1} if c in nl else {})) for c in added]
    db['ev']=(db.get('ev',[])+ev)[-80:]
    db['dl']=dict(sorted({**db.get('dl',{}),**dl}.items()))
    db['thieu']=[{'c':c,'ly_do':w} for c,w in thieu]
    print('Thiếu dữ liệu chỉ căn:',[c for c,_ in thieu])
    db['soldLog']=sorted(set(db.get('soldLog',[])+sold))
    db['units']=sorted(units.values(),key=lambda u:u['c'])
    if stamp and stamp>db.get('updated',''): db['updated']=stamp  # không lùi ngày cập nhật
    db['pending']=[{'c':c,'old':o,'new':n} for c,o,n in pchg]
    json.dump(db,open(DATA,'w',encoding='utf8'),ensure_ascii=False,separators=(',',':'))
    print(f'ARIA: còn {len(units)} căn. Bán mới: {len(sold)} {sold}. Thêm mới: {len(added)} {added}. Giá thay đổi (chưa áp, cần anh Hoàng duyệt): {len(pchg)} {pchg}')
if __name__=='__main__': main(sys.argv[1],sys.argv[2] if len(sys.argv)>2 else None)
