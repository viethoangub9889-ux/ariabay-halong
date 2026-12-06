"""Cập nhật data/units.json từ Google Sheet ARIABAY_GHC của CĐT (sheet 'GHC TÒA M', 'GHC TÒA S').
Quy tắc (anh Hoàng): giỏ hàng là MỘT PHẦN quỹ căn -> giữ căn cũ, thêm căn mới, bỏ căn có tên Đại lý (đã bán).
Giá đổi -> KHÔNG tự đổi, ghi vào 'pending' và in ra để hỏi anh Hoàng.
Dùng: python3 scripts/build_units.py ghc.xlsx [YYYY-MM-DD]"""
import json,sys,os,re,openpyxl
ROOT=os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
DATA=os.path.join(ROOT,'data','units.json')
KIND={'STU':'Studio','STUDIO':'Studio','1PN':'1PN','1PN+1':'1PN+1','1PN+':'1PN+1','2PN':'2PN','3PN':'3PN'}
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
                units[c]={'c':c,'t':c[0],'f':c.split('-')[1],'k':k,'a':round(a,2) if a else None,'p':p,'v':''}
                added.append(c)
    db['soldLog']=sorted(set(db.get('soldLog',[])+sold))
    db['units']=sorted(units.values(),key=lambda u:u['c'])
    if stamp: db['updated']=stamp
    db['pending']=[{'c':c,'old':o,'new':n} for c,o,n in pchg]
    json.dump(db,open(DATA,'w',encoding='utf8'),ensure_ascii=False,separators=(',',':'))
    print(f'ARIA: còn {len(units)} căn. Bán mới: {len(sold)} {sold}. Thêm mới: {len(added)} {added}. Giá thay đổi (chưa áp, cần anh Hoàng duyệt): {len(pchg)} {pchg}')
if __name__=='__main__': main(sys.argv[1],sys.argv[2] if len(sys.argv)>2 else None)
