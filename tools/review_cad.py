from pathlib import Path
from cadscene import Scene
import openpyxl
out=Path(__file__).resolve().parents[1]/'review'
out.mkdir(exist_ok=True)
def page(code,title):
 global s,t,l
 s=Scene()
 t,l=s.text,s.line
 s.rect(6,6,408,285,'FRAME')
 t(14,278,title,5.6,'TITLE')
 t(405,278,code+'    /    R01     2026-12-14',4,'TITLE','right')
 l(6,273,414,273,'FRAME')
 l(6,22,414,22,'FRAME')
 t(14,12,'薄片全景成像    /    三轴控制底板    /    方案复核稿    /    未核实实物，禁止据此投板',3.2)
 t(405,12,'8fec638   +   双灯分控提案',3,'NET','right')
def save(code):
 s.to_dxf(str(out/(code+'.dxf')))
 s.to_png(str(out/(code+'.png')),150)
def box(x,y,w,title,left,right=()):
 h=13+max(len(left),len(right))*7
 s.rect(x,y-h,w,h)
 t(x+w/2,y-6,title,3.2,'SYM','center')
 l(x,y-9,x+w,y-9,'SYM')
 for sign,items in [(-1,left),(1,right)]:
  for i,(pin,net) in enumerate(items):
   yy=y-14-i*7
   xx=x if sign<0 else x+w
   t(xx-3*sign,yy-1,pin,2.7,'TEXT','left' if sign<0 else 'right')
   l(xx,yy,xx+6*sign,yy)
   t(xx+7*sign,yy-1,net,2.8,'NET','right' if sign<0 else 'left')
def pins(nets):return [(str(i+1),n) for i,n in enumerate(nets)]
axes=[('R','D2 D3 D8','PUL DIR_R ENA_R'),('X1','D9 D10 D11','STEP1 DIR1 EN1'),('X2','D12 D13 A5','STEP2 DIR2 EN2')]
rows=[]
def wire(w,a,b,n):
 rows.append([f'W{w:02}-{1+sum(x[0].startswith(f"W{w:02}-") for x in rows):02}',a,b,n])
wire(1,'G1 +V','J1.1','24V_IN')
wire(2,'G1 -V','J1.2','0V')
wire(3,'G1 PE','机壳接地点','PE')
for i in range(3):
 for k,ph in enumerate(['A+','A-','B+','B-']):
  wire(4+i,f'J{i+6}.{k+1}',f'M{i+1} {ph}',f'M{i+1}'+ph)
for i,n in enumerate(['L1P','L1N','L2P','L2N']):wire(7,f'J9.{i+1}',n[:2]+(' +' if i%2==0 else ' -'),n)
for i,n in enumerate(['+5V','0V','SQ1','SQ2','SQ3','SQ4']):wire(8,f'J10.{i+1}',['SQ1~4 VCC','SQ1~4 GND','X1 近 OUT','X1 远 OUT','X2 近 OUT','X2 远 OUT'][i],n)
for i,n in enumerate(['+24V','0V','IDX','PE']):wire(9,f'J11.{i+1}',f'P4.{i+1}',n)
for i,n in enumerate(['+24V','0V','IDX']):wire(10,f'P4.{i+1}',['B1 棕','B1 蓝','B1 黑'][i],n)
assert len(rows)==32 and len(set(r[0] for r in rows))==32
page('EL-01','系统接线图    /    控制底板与现场线束')
s.rect(137,56,130,207)
t(202,250,'控制底板',5,'SYM','center')
t(202,238,'U1   UNO R3',3.8,'NET','center')
for j,(a,b,c) in enumerate([('G1  24 V 电源','W01 / W02','J1'),('U5  降压模块','24 V / 0 V','J2'),('上位机 USB','串口','U1 USB'),('SQ1~4  行程开关','W08   6 芯','J10'),('P4  转台零点接口','W09   4 用 2 备','J11'),('M1  转台','W04   4 芯','J6'),('M2  滑台 X1','W05   4 芯','J7'),('M3  滑台 X2','W06   4 芯','J8'),('L1  背光','W07   1 / 2','J9.1-2'),('L2  同轴光','W07   3 / 4','J9.3-4')]):
 y=226-j%5*37
 x=15 if j<5 else 330
 s.rect(x,y-9,73,18)
 t(x+36,y-1,a,3.4,'TEXT','center')
 p,q=(88,137) if j<5 else (267,330)
 l(p,y,q,y)
 t((p+q)/2,y+3,b,2.8,'NET','center')
 t(143 if j<5 else 261,y-1,c,3.4,'SYM','left' if j<5 else 'right')
l(50,235,50,251)
t(17,255,'W03    G1 PE 至机壳',3)
l(50,69,50,52)
t(56,57,'W10',3)
s.rect(15,36,73,16)
t(51,42,'B1  接近开关',3.3,'TEXT','center')
s.lines(202,191,['U2 / U3 / U4','TMC2209 x 3','','U6 / U7','PT4115 x 2','','针号见 EL-03','网络见 EL-05A/B'],3.6,2,'NET','center')
t(106,42,'绿色连线表示线束，电机中间航空插头的针序待实物确认。U5 输出回接逻辑电源见 EL-05B。',3)
t(106,31,'范围为电源直流侧和运动照明控制。相机、集线器与市电入口另行设计。',3)
save('EL-01')
page('EL-03','逐芯接线表    /    端子与网络')
for x,part in [(14,rows[:16]),(215,rows[16:])]:
 for i,row in enumerate([['线号','起点','终点','网络']]+part):
  y=264-i*12
  for a,b,v in zip([0,36,80,149],[36,80,149,192],row):
   s.rect(x+a,y-12,b-a,12,'FRAME',.13)
   t(x+a+4,y-8,v,3.2,'NET' if i and a==149 else 'TEXT')
s.lines(16,49,['J11 与 P4 的 5、6 脚均预留。4 脚为 PE，远端处理待核。SQ 电源在现场分支，逐个核对模块端序。','电机相别沿用 EL-05 网络名，实际线色和 P1~P3 针号须实测。J2 属板内辅助供电，见 EL-05B。','W01~W10 对应原 EL-03 的 W1~W10。旧 BOM 线材行不作为线号依据。'],3.2,2.8)
save('EL-03')
page('EL-05A','控制原理图    /    三轴运动与输入')
box(52,263,64,'U1   UNO R3',[('5V','+5V'),('GND','0V')]+[(f'A{i}',n) for i,n in enumerate(['SQ1','SQ2','SQ3','SQ4','IDX'])]+[('D5','PWM_BG'),('D6','PWM_CO')],[(p,n) for _,ps,ns in axes for p,n in zip(ps.split(),ns.split())])
for i,(a,ps,ns) in enumerate(axes):
 y=263-i*73
 nets=[f'M{i+1}'+ph for ph in ['A+','A-','B+','B-']]
 box(200,y,70,f'U{i+2} / J{i+3}   TMC2209  {a}',list(zip(['STEP','DIR','EN'],ns.split()))+[('VIO','+5V'),('VMOT','+24V'),('GND','0V'),('MS1','0V'),('MS2','+5V')],list(zip(['A1','A2','B1','B2'],nets)))
 box(354,y,41,f'J{i+6}   M{i+1}',pins(nets))
box(50,178,64,'J10   限位',pins(['+5V','0V','SQ1','SQ2','SQ3','SQ4']))
box(50,113,64,'J11   转台零点',pins(['+24V','0V','IDX','PE','NC','NC']))
t(142,151,'+5V',3,'NET')
l(147,149,147,140)
s.rect(145,130,4,10)
l(147,130,147,120)
t(152,134,'R1  4k7',2.7)
t(143,115,'IDX',3,'NET')
s.lines(16,47,['同名网络相连。模块按功能脚标注，须复核实际引脚顺序、接近开关输出及限位极性。','MS1 / MS2 按旧图记录。原 800 脉冲每转假设待修正，禁止按旧参数直接执行分度。','D6 为同轴光提案，现有固件占作 B 轴 STEP。须先释放该轴并同步修改控制命令。'],3.2,2.7)
save('EL-05A')
page('EL-05B','供电与照明原理图    /    双通道分控提案')
def res(x,y,ref):
 l(x,y,x+4,y)
 s.rect(x+4,y-1.7,12,3.4)
 l(x+16,y,x+20,y)
 t(x+10,y+4,ref,2.8,'TEXT','center')
def diode(x,y,ref):
 l(x,y,x+6,y)
 s.poly([(x+6,y-3),(x+6,y+3),(x+12,y)])
 l(x+12,y-3,x+12,y+3,'SYM')
 l(x+12,y,x+18,y)
 t(x+9,y+5,ref,2.7,'TEXT','center')
def dot(x,y):s.circle(x,y,.6,'WIRE',.8)
def cap(x,y,name):
 l(x,y,x,y-12)
 for a in [12,14]:l(x-3,y-a,x+3,y-a,'SYM')
 l(x,y-14,x,y-23)
 t(x+5,y-14,name,2.6)
 t(x-3,y-28,'0V',2.8,'NET')
box(20,261,27,'J1',[],[('1',''),('2','0V')])
l(53,247,66,247)
res(66,247,'F1 / F2  5A')
l(86,247,101,247)
diode(101,247,'D1 SS34')
l(119,247,212,247)
t(214,246,'+24V',3,'NET')
for x,a in [(134,'C1'),(177,'C2')]:
 dot(x,247)
 cap(x,247,a+' 100u/50V')
box(262,261,30,'J2',pins(['+24V','0V']))
box(337,261,48,'U5  LM2596',[('IN+','+24V'),('IN-','0V')],[('OUT+','+5V'),('OUT-','0V')])
t(17,207,'输入保护需复核 D1 持续电流与保险配合。USB 与 U5 供电路径须防止反灌。电容 C1~C4 均为 50 V。',3)
for i in range(2):
 x=15+200*i
 t(x,190,['L1   背光    LC-FL6252-W','L2   同轴光    LC-CO68-W'][i],4,'TITLE')
 box(x+50,142,56,f'U{6+i}   PT4115',[('VIN','+24V'),('GND','0V'),('DIM','DIM'+str(i+1))],[('CSN',f'L{i+1}P'),('SW',f'SW{i+1}')])
 t(x,164,'+24V',3,'NET')
 l(x+14,165,x+60,165)
 dot(x+21,165)
 cap(x+21,165,'C'+str(3+i)+' 10u')
 res(x+60,165,['R4 0.5R','R5 0.25R'][i])
 l(x+80,165,x+113,165)
 t(x+115,164,f'L{i+1}P',3,'NET')
 box(x+154,145,30,'J9',[(str(2*i+1),f'L{i+1}P'),(str(2*i+2),f'L{i+1}N')])
 t(x,93,['PWM_BG','PWM_CO'][i],3,'NET')
 l(x+21,94,x+40,94)
 res(x+40,94,['R6 1k','R7 1k 新增'][i])
 l(x+60,94,x+82,94)
 t(x+84,93,f'DIM{i+1}',3,'NET')
 t(x,71,f'SW{i+1}',3,'NET')
 l(x+12,72,x+153,72)
 dot(x+35,72)
 l(x+35,72,x+35,52)
 l(x+35,52,x+66,52)
 diode(x+66,52,f'D{2+i} SS34')
 l(x+84,52,x+109,52)
 t(x+111,51,'+24V',3,'NET')
 # replace continuous line with coil
 s.ents.remove(('L','WIRE',(x+12,72,x+153,72,.25)))
 l(x+12,72,x+66,72)
 import math
 s.poly([(x+66+j/2,72+3*abs(math.sin(math.pi*j/12))) for j in range(49)],'SYM',closed=False)
 l(x+90,72,x+153,72)
 t(x+68,79,f'L{3+i} 47uH',3)
 t(x+155,71,f'L{i+1}N',3,'NET')
t(15,32,'仅当灯具支持外置恒流且压差足够时评估此拓扑。24 V 成品灯须先查输入接口。R7、D6 与分控网络尚未实施。',3)
save('EL-05B')
book=openpyxl.load_workbook(next((out.parent/'BOM').glob('BOM*.xlsx')),read_only=True)
md=['# 三轴样机物料核对表','', '按原 BOM 前两页汇总。原位号 F1 合并一次，旧线材三行改由 EL-03 线束定义管理。数量为原表记录，未计备件。','','|位号|数量|名称|规格|原表料号|来源|','|---|---:|---|---|---|---|']
seen=set()
for sheet,source in zip(book.worksheets,['整机','底板']):
 for r in list(sheet.values)[1:]:
  ref=r[3]
  if ref.startswith('W') or ref=='F1' and ref in seen:continue
  ids=set(ref.split(','))
  assert not seen & ids and len(ids)==r[1]
  seen.update(ids)
  md.append('|'+ '|'.join(map(str,[ref,r[1],r[2],r[5],r[6],source]))+'|')
assert len(md)==40
md+=['','## 另列项目','','- 方案增量为 R7 一只 1 kΩ，仅在 PT4115 双通道方案确定后采购。','- W01 与 W02 为直流正负线，W03 为机壳保护连接。W04 至 W06 各四芯，W07 四芯，W08 六芯，W09 六芯用四芯，W10 三芯。长度与配对插头按机箱走线核算。','- P1 至 P3、X1 和 X2 在原整机表中出现，插接位置待核。端子排 X1/X2 与滑台重名，建议端子排改标 XT1/XT2。','- 当前表限于运动及照明子系统，整机相机、USB 汇接、保护器件和供电附件另计。']
(out/'BOM.md').write_text('\n'.join(md)+'\n',encoding='utf8')
