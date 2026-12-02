from openpyxl import Workbook
from openpyxl.styles import Font, PatternFill, Alignment, Border, Side
wb=Workbook(); ws=wb.active; ws.title="Kichik xarajatlar"
A='Arial'; G='1A543E'; Y='FFF4CC'
def f(b=False,c='000000',s=11): return Font(name=A,bold=b,color=c,size=s)
ws['A1']="Kichik xarajatlar kalkulyatori — Baraka EDU"; ws['A1'].font=f(True,G,14)
ws['A2']="Sariq kataklarni oʻzingiz toʻldiring: narx va haftada necha marta. Qolgani oʻzi hisoblanadi."; ws['A2'].font=f(False,'555555',10)
ws['A4']="Oyligingiz (qoʻlga, soʻm)"; ws['A4'].font=f(True); ws['B4']=6400000
ws['C4']="← misol: oʻrtacha oylik 7 274 000 dan 12% soliqdan keyin"; ws['C4'].font=f(False,'777777',9)
hdr=["Xarajat","Bir marta (soʻm)","Haftada necha marta","Oyiga (soʻm)","Yiliga (soʻm)"]
for i,h in enumerate(hdr):
    c=ws.cell(6,i+1,h); c.font=f(True,'FFFFFF'); c.fill=PatternFill('solid',fgColor=G); c.alignment=Alignment(horizontal='center',wrap_text=True)
rows=[("Kofe",25000,5),("Taksi",15000,3),("Gazak / shirinlik",10000,5),("Ichimlik / suv",6000,5),("Yetkazib berish (ovqat)",45000,1),("",None,None),("",None,None),("",None,None)]
thin=Side(style='thin',color='DDDDDD')
for r,(n,p,k) in enumerate(rows,start=7):
    ws.cell(r,1,n); ws.cell(r,2,p); ws.cell(r,3,k)
    ws.cell(r,4,f'=B{r}*C{r}*52/12'); ws.cell(r,5,f'=B{r}*C{r}*52')
    for c in range(1,6):
        cc=ws.cell(r,c); cc.font=f(); cc.border=Border(bottom=thin)
        if c in (1,2,3): cc.fill=PatternFill('solid',fgColor=Y); cc.font=f(c=('0000FF' if c>1 else '000000'))
        if c>1: cc.number_format='#,##0;-#,##0;-'
ws['B4'].fill=PatternFill('solid',fgColor=Y); ws['B4'].font=f(True,'0000FF'); ws['B4'].number_format='#,##0'
ws['A16']="JAMI"; ws['A16'].font=f(True,G)
ws['D16']='=SUM(D7:D14)'; ws['E16']='=SUM(E7:E14)'
ws['A18']="Bu necha oylik?"; ws['A18'].font=f(True,'D6342C',12)
ws['E18']='=IF(B4>0,E16/B4,0)'; ws['E18'].number_format='0.0" oylik"'; ws['E18'].font=f(True,'D6342C',12)
ws['A19']="5 yilda (soʻm)"; ws['A19'].font=f(True); ws['E19']='=E16*5'
for c in ('D16','E16','E19'): ws[c].number_format='#,##0'; ws[c].font=f(True)
ws['A21']="Hisob: haftada N marta × 52 hafta. Oyiga = yiliga ÷ 12. Raqamlar — misol, oʻzingiznikini yozing."; ws['A21'].font=f(False,'777777',9)
for col,w in zip('ABCDE',(30,18,18,16,18)): ws.column_dimensions[col].width=w
ws.row_dimensions[6].height=32; ws.freeze_panes='A7'
wb.save('Kichik_xarajatlar.xlsx')
