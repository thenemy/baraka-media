import sys; sys.path.insert(0,'/home/claude/demo'); from uzlat import uz
from openpyxl import Workbook
from openpyxl.styles import Font, PatternFill, Alignment, Border, Side
from openpyxl.worksheet.datavalidation import DataValidation
wb=Workbook()
GREEN='1A543E'; GOLD='E8B63C'; CREAM='FBF6EC'; RED='D6342C'; YEL='FFF2B3'
H=Font(name='Arial',bold=True,color='FFFFFF',size=11); B=Font(name='Arial',size=11); BB=Font(name='Arial',size=11,bold=True)
T=Font(name='Arial',bold=True,size=16,color=GREEN); NOTE=Font(name='Arial',italic=True,size=10,color='666666')
fH=PatternFill('solid',fgColor=GREEN); fIn=PatternFill('solid',fgColor=YEL); fTot=PatternFill('solid',fgColor='F3E4D0')
thin=Side(style='thin',color='D9CBB0'); bd=Border(left=thin,right=thin,top=thin,bottom=thin)
NUM='#,##0;-#,##0;"-"'
def hdr(ws,row,cols):
    for c,v in enumerate(cols,1):
        x=ws.cell(row,c,uz(v)); x.font=H; x.fill=fH; x.alignment=Alignment(horizontal='center',vertical='center',wrap_text=True); x.border=bd
    ws.row_dimensions[row].height=34

# 1) Kunlik daftar
ws=wb.active; ws.title='Kunlik daftar'
ws['A1']=uz("Do'kon daftari — kunlik yozuv"); ws['A1'].font=T
ws['A2']=uz("Sariq kataklarni har kuni to'ldiring (so'mda). Kechasi 5 daqiqa. Birinchi qator — namuna, o'chirib yozishingiz mumkin."); ws['A2'].font=NOTE
hdr(ws,4,['Sana',"Uyga olindi (so'm)","Muddati o'tdi (so'm)","Qarzga berildi (so'm)","Qarz qaytdi (so'm)",'Izoh'])
ex=['2026-11-01',18000,12000,100000,50000,"non, sut uyga; sut muddati o'tdi; Aziz aka qarz"]
for r in range(5,36):
    for c in range(1,7):
        x=ws.cell(r,c); x.border=bd; x.font=B
        if 2<=c<=5: x.number_format=NUM; x.fill=fIn
        if c==1: x.fill=fIn; x.number_format='dd.mm.yyyy'
        if c==6: x.fill=fIn
import datetime
ws['A5']=datetime.date(2026,11,1)
for c,v in zip(range(2,7),ex[1:]): ws.cell(5,c,uz(v) if isinstance(v,str) else v)
ws['A36']=uz('JAMI oy'); ws['A36'].font=BB
for c,col in zip(range(2,6),'BCDE'):
    x=ws.cell(36,c,f'=SUM({col}5:{col}35)'); x.font=BB; x.number_format=NUM; x.fill=fTot; x.border=bd
ws['A36'].fill=fTot; ws['A36'].border=bd
for col,w in zip('ABCDEF',[14,18,18,20,18,44]): ws.column_dimensions[col].width=w
ws.freeze_panes='A5'

# 2) Qarz daftari
q=wb.create_sheet('Qarz daftari')
q['A1']=uz("Qarz daftari — kim qancha qarz"); q['A1'].font=T
q['A2']=uz("Har bir qarzdor — bitta qator. Qoldiq va holat o'zi hisoblanadi. Chegara: bir kishiga qancha qarz berasiz — B3 ga yozing."); q['A2'].font=NOTE
q['A3']=uz('Bir kishiga chegara:'); q['A3'].font=BB; q['B3']=300000; q['B3'].number_format=NUM; q['B3'].fill=fIn; q['B3'].font=Font(name='Arial',bold=True,color='0000FF')
hdr(q,5,['Ism','Telefon','Qarz sanasi',"Qarz (so'm)","Qaytardi (so'm)","Qoldiq (so'm)",'Qaytarish muddati','Holat'])
for r in range(6,56):
    for c in range(1,9):
        x=q.cell(r,c); x.border=bd; x.font=B
        if c in (1,2,3,4,5,7): x.fill=fIn
        if c in (4,5,6): x.number_format=NUM
        if c in (3,7): x.number_format='dd.mm.yyyy'
    q.cell(r,6,f'=IF(D{r}="","",D{r}-E{r})')
    q.cell(r,8,f'=IF(D{r}="","",IF(F{r}<=0,"{uz("Yopildi ✓")}",IF(AND(G{r}<>"",G{r}<TODAY()),"{uz("Muddati o‘tdi!")}",IF(F{r}>$B$3,"{uz("Chegaradan oshdi")}","{uz("Ochiq")}"))))')
q['A6']='Aziz aka'; q['B6']='+998 90 000 00 00'; q['C6']=datetime.date(2026,11,1); q['D6']=100000; q['E6']=50000; q['G6']=datetime.date(2026,12,1)
q['A56']=uz('JAMI daftarda'); q['A56'].font=BB; q['A56'].fill=fTot
for c,col in ((4,'D'),(5,'E'),(6,'F')):
    x=q.cell(56,c,f'=SUM({col}6:{col}55)'); x.font=BB; x.number_format=NUM; x.fill=fTot; x.border=bd
for col,w in zip('ABCDEFGH',[22,18,14,16,16,16,18,20]): q.column_dimensions[col].width=w
q.freeze_panes='A6'

# 3) Oylik natija
o=wb.create_sheet('Oylik natija')
o['A1']=uz("Oylik natija — hisob va aslida"); o['A1'].font=T
o['A2']=uz("Sariq kataklarga oy oxirida do'kon raqamlarini yozing. Qolgani o'zi hisoblanadi. Namuna raqamlar — videodagi do'kon."); o['A2'].font=NOTE
rows=[
 ("Savdo (oy)",50000000,'in'),
 ("Tovar xarajati",36000000,'in'),
 ("Ijara",4000000,'in'),
 ("Ish haqi (maosh)",6000000,'in'),
 ("Aylanma solig'i stavkasi",0.04,'pct'),
 ("Aylanma solig'i",'=B4*B8','f'),
 ("Ijtimoiy soliq (maoshning 12%)",'=B7*0.12','f'),
 ("Hisob bo'yicha foyda",'=B4-B5-B6-B7-B9-B10','tot'),
 ("Dividend solig'i (5%)",'=MAX(0,B11)*0.05','f'),
 ("Hisob bo'yicha qo'lga",'=B11-B12','tot'),
 ("",None,'sp'),
 ("Uyga olindi (Kunlik daftardan)","='Kunlik daftar'!B36",'link'),
 ("Muddati o'tdi (Kunlik daftardan)","='Kunlik daftar'!C36",'link'),
 ("Foyda — teshiklardan keyin",'=B11-B15-B16','tot'),
 ("Dividend solig'i (5%)",'=MAX(0,B17)*0.05','f'),
 ("ASLIDA qo'lga",'=B17-B18','big'),
 ("Sezilmay ketdi (oy)",'=B13-B19','red'),
 ("",None,'sp'),
 ("Daftarda turgan qarz (Qarz daftaridan)","='Qarz daftari'!F56",'link'),
]
r=4
for label,val,kind in rows:
    a=o.cell(r,1,uz(label)); a.font=B
    if val is not None:
        b=o.cell(r,2,val); b.number_format=NUM; b.border=bd; a.border=bd
        if kind=='in': b.fill=fIn; b.font=Font(name='Arial',color='0000FF')
        elif kind=='pct': b.fill=fIn; b.font=Font(name='Arial',color='0000FF'); b.number_format='0.0%'
        elif kind=='link': b.font=Font(name='Arial',color='008000')
        elif kind in ('tot',): a.font=BB; b.font=BB; b.fill=fTot; a.fill=fTot
        elif kind=='big': a.font=Font(name='Arial',bold=True,size=13,color=GREEN); b.font=Font(name='Arial',bold=True,size=13,color=GREEN); b.fill=fTot; a.fill=fTot
        elif kind=='red': a.font=Font(name='Arial',bold=True,size=13,color=RED); b.font=Font(name='Arial',bold=True,size=13,color=RED)
        else: b.font=B
    r+=1
o['A27']=uz("Eslatma: soliq stavkalari — namuna (aylanma soliq 4%, ijtimoiy 12%, dividend 5%). O'z rejimingizni buxgalteringizdan aniqlang."); o['A27'].font=NOTE
o['A28']=uz("Baraka EDU · barakaeducation.uz · Kelajagingiz barakasi"); o['A28'].font=Font(name='Arial',bold=True,color=GREEN)
o.column_dimensions['A'].width=44; o.column_dimensions['B'].width=20
wb.move_sheet('Oylik natija',offset=-2)
wb.active=0
wb.save('/home/claude/tbl/Dokon_daftari.xlsx'); print('ok')
