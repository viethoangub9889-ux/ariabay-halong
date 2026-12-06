"""Cập nhật data/units.json từ Google Sheet ARIABAY_GHC của CĐT (sheet 'GHC TÒA M', 'GHC TÒA S').
Quy tắc (anh Hoàng): giỏ hàng là MỘT PHẦN quỹ căn -> giữ căn cũ, thêm căn mới, bỏ căn có tên Đại lý (đã bán).
Giá đổi -> KHÔNG tự đổi, ghi vào 'pending' và in ra để hỏi anh Hoàng.
Dùng: python3 scripts/build_units.py ghc.xlsx [YYYY-MM-DD]"""
import json,sys,os,re,openpyxl
ROOT=os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
DATA=os.path.join(ROOT,'data','units.json')
KIND={'STU':'Studio','STUDIO':'Studio','1PN':'1PN','1PN+1':'1PN+1','1PN+':'1PN+1','2PN':'2PN','3PN':'3PN'}

# View theo mặt căn, anh Hoàng chốt 06/12/2026 (chỉ tòa M tầng 5–14, đã có mặt bằng CĐT).
_HO,_VINH='Hồ nhạc nước','Đảo Rều – Vịnh'
def view_of(c):
    t,f,a=c.split('-')
    if t!='M': return ''
    fl=13 if f=='12A' else (int(f) if f.isdigit() else 99)
    if fl<5 or fl>14: return ''
    n=int(a[:-1]) if a.endswith('A') else int(a)
    if a=='12A' or 10<=n<=15: return _VINH
    if a in ('01','02','03','03A','05'): return _VINH
    if 6<=n<=9: return _HO
    top_hi=41 if fl<=12 else 37
    if 16<=n<=20: return _HO
    if fl<=12:
        if 21<=n<=27: return _VINH
        if 28<=n<=top_hi: return _HO
    else:
        if 21<=n<=25: return _VINH
        if 26<=n<=top_hi: return _HO
    return ''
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
    sold=[];added=[];pchg=[]
    for name in ('GHC TÒA M','GHC TÒA S'):
        ws=wb[name]
        for r in ws.iter_rows(min_row=2,values_only=True):
            if not r or not r[1]: continue
            c=str(r[1]).strip().upper()
            if not re.match(r'^[MS]-\w+-\w+$',c): continue
            if len(r)>6 and r[6] not in (None,'') and str(r[6]).strip():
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
    for u in units.values():
        if not u.get('v'): u['v']=view_of(u['c'])
    db['soldLog']=sorted(set(db.get('soldLog',[])+sold))
    db['units']=sorted(units.values(),key=lambda u:u['c'])
    if stamp: db['updated']=stamp
    db['pending']=[{'c':c,'old':o,'new':n} for c,o,n in pchg]
    json.dump(db,open(DATA,'w',encoding='utf8'),ensure_ascii=False,separators=(',',':'))
    print(f'ARIA: còn {len(units)} căn. Bán mới: {len(sold)} {sold}. Thêm mới: {len(added)} {added}. Giá thay đổi (chưa áp, cần anh Hoàng duyệt): {len(pchg)} {pchg}')
if __name__=='__main__': main(sys.argv[1],sys.argv[2] if len(sys.argv)>2 else None)
