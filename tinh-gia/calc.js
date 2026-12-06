/* Công thức theo phiếu tính giá (PTG) Aria Bay "PTG ARIA BAY - C/S mới nhất" (SRT, 25/11/2026)
   và CSBH chính (BIM Land/Syrena). Thứ tự trừ: CS đặc biệt theo loại căn -> ghép đôi 2% -> CK phương án. */
(function(g){
const R=Math.round;
const METHODS=[
 {id:'95',name:'Thanh toán sớm 95%',ck:0.16,short:'Sớm 95%'},
 {id:'50',name:'Thanh toán sớm 50%',ck:0.10,short:'Sớm 50%'},
 {id:'td',name:'Thanh toán theo tiến độ',ck:0.04,short:'Tiến độ'},
 {id:'nh',name:'Vay ngân hàng',ck:0,short:'Vay NH'}
];
const SPECIAL=k=>k==='Studio'?30e6:(k==='1PN'||k==='1PN+1')?40e6:50e6; // Stu 30tr, 1PN/1PN+ 40tr, 2PN/3PN 50tr
function workday(d,n){const x=new Date(d);while(n>0){x.setDate(x.getDate()+1);const w=x.getDay();if(w!==0&&w!==6)n--;}return x}
function addDays(d,n){const x=new Date(d);x.setDate(x.getDate()+n);return x}
function price(list,mid,gd,kind){
  const m=METHODS.find(x=>x.id===mid);
  const pre=list/1.1;
  const sp=SPECIAL(kind);
  const rf=gd?R((pre-sp)*0.02):0;
  const ck=m.ck?R((pre-sp-rf)*m.ck):0;
  const net=pre-sp-rf-ck;
  const vat=net*0.1, withVat=net+vat, kpbt=net*0.02, total=withVat+kpbt;
  return {m,list,pre,sp,rf,ck,net,vat,withVat,kpbt,total};
}
function schedule(p,d0,ttdc){
  const G=p.withVat, id=p.m.id, rows=[];
  const add=(n,pct,amt,date,note,extra)=>rows.push(Object.assign({n,pct,amt,date,note},extra||{}));
  add('Tiền đặt cọc','',ttdc,d0,'Ký thỏa thuận đặt cọc, khấu trừ vào Đợt 1');
  const d1=workday(d0,7);
  const tail=k=>{
    add('Đợt '+k,'25% + KPBT + VAT của 5%',R(0.25*G+p.kpbt+p.vat*0.05),null,'Theo thông báo bàn giao');
    const paid=rows.reduce((s,r)=>s+(r.amt||0),0);
    add('Đợt '+(k+1),'5% chưa VAT',p.total-paid,null,'Theo thông báo bàn giao, CĐT trả lãi 9%/năm đến khi có thông báo cấp GCN');
    add('Đợt '+(k+2),'5% chưa VAT',0,null,'Thông báo cấp GCN, khấu trừ từ đợt trước',{ded:true});
  };
  add('Đợt 1','10%',R(0.1*G)-ttdc,d1,'7 ngày làm việc sau TTĐC, ký HĐMB');
  if(id==='95'){
    add('Đợt 2','85%',R(0.85*G),addDays(d1,20),'Đợt 1 + 20 ngày');
    add('Đợt 3','KPBT + VAT của 5%',R(p.kpbt+p.vat*0.05),null,'Theo thông báo bàn giao');
    const paid=rows.reduce((s,r)=>s+(r.amt||0),0);
    add('Đợt 4','5% chưa VAT',p.total-paid,null,'Theo thông báo bàn giao, CĐT trả lãi 9%/năm đến khi có thông báo cấp GCN');
    add('Đợt 5','5% chưa VAT',0,null,'Thông báo cấp GCN, khấu trừ từ Đợt 4',{ded:true});
  }else if(id==='50'){
    let d=addDays(d1,20);add('Đợt 2','40%',R(0.4*G),d,'Đợt 1 + 20 ngày');
    d=addDays(d,60);add('Đợt 3','10%',R(0.1*G),d,'Đợt 2 + 60 ngày');
    d=addDays(d,60);add('Đợt 4','10%',R(0.1*G),d,'Đợt 3 + 60 ngày');
    tail(5);
  }else if(id==='td'){
    let d=d1;const st=[[30,.1],[30,.1],[60,.05],[60,.05],[60,.05],[90,.05],[90,.05],[90,.05],[90,.05],[120,.05]];
    st.forEach((s,i)=>{d=addDays(d,s[0]);add('Đợt '+(i+2),R(s[1]*100)+'%',R(s[1]*G),d,'Đợt '+(i+1)+' + '+s[0]+' ngày')});
    tail(12);
  }else{
    let d=addDays(d1,30);add('Đợt 2','10%',R(0.1*G),d,'Đợt 1 + 30 ngày');
    d=addDays(d,30);add('Đợt 3','10%',R(0.1*G),d,'Đợt 2 + 30 ngày');
    d=addDays(d,45);add('Đợt 4','65%',R(0.65*G),d,'Ngân hàng giải ngân, hỗ trợ lãi suất 0% trong 24 tháng',{bank:true});
    add('Đợt 5','KPBT + VAT của 5%',R(p.kpbt+p.vat*0.05),null,'Theo thông báo bàn giao');
    const paid=rows.reduce((s,r)=>s+(r.amt||0),0);
    add('Đợt 6','5% chưa VAT',p.total-paid,null,'Thông báo cấp GCN');
  }
  return rows;
}
g.PB={METHODS,price,schedule,workday,addDays,SPECIAL};
})(typeof window!=='undefined'?window:globalThis);
