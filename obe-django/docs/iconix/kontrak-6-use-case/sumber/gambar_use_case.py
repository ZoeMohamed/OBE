"""Gambar use case diagram 6 use case (kontrak bimbingan 10 Des 2026) ke SVG."""
import math, pathlib, sys
W,H=1400,760
SYS=(310,40,1090,720)  # x1,y1,x2,y2 batas sistem
UC={  # id: (cx, cy, label)
 'UC1':(500,130,'Mengelola Kurikulum'),
 'UC2':(500,560,'Mengelola RPS'),
 'UC3':(500,670,'Mengelola Nilai'),
 'UC5':(890,250,'Melihat Matriks CPL'),
 'UC4':(890,385,'Melihat Radar CPL Mahasiswa'),
 'UC6':(890,560,'Melihat Jejak Capaian'),
}
RX,RY=150,36
ACT={'Kaprodi':(150,170),'Dosen Pengampu':(150,470),'Dosen Wali':(1250,280),'Mahasiswa':(1250,480)}
LINKS={'Kaprodi':['UC1','UC5','UC4'],'Dosen Pengampu':['UC2','UC3','UC5','UC4'],'Dosen Wali':['UC5','UC4'],'Mahasiswa':['UC4']}
def edge(cx,cy,tx,ty):
    a=math.atan2(ty-cy,tx-cx);t=math.atan2(RX*math.sin(a),RY*math.cos(a))
    return cx+RX*math.cos(t),cy+RY*math.sin(t)
o=[f'<svg xmlns="http://www.w3.org/2000/svg" width="{W}" height="{H}" viewBox="0 0 {W} {H}" font-family="Arial, Helvetica, sans-serif">',
   '<rect width="100%" height="100%" fill="#fff"/>',
   '<defs><marker id="open" markerWidth="12" markerHeight="12" refX="10" refY="6" orient="auto"><path d="M0,0 L10,6 L0,12" fill="none" stroke="#222" stroke-width="1.4"/></marker></defs>']
x1,y1,x2,y2=SYS
o.append(f'<rect x="{x1}" y="{y1}" width="{x2-x1}" height="{y2-y1}" fill="#fafafa" stroke="#222" stroke-width="1.5"/>')
o.append(f'<text x="{x1+14}" y="{y1+26}" font-size="17" font-weight="bold">OBELIKS – Sistem Pengukuran CPL</text>')
for name,(ax,ay) in ACT.items():
    side=1 if ax<W/2 else -1
    for u in LINKS[name]:
        cx,cy,_=UC[u];sx,sy=ax+side*22,ay-10;ex,ey=edge(cx,cy,sx,sy)
        o.append(f'<line x1="{sx}" y1="{sy}" x2="{ex:.1f}" y2="{ey:.1f}" stroke="#444" stroke-width="1.3"/>')
cx,cy,_=UC['UC4'];dx,dy,_=UC['UC6']
o.append(f'<line x1="{cx}" y1="{cy+RY}" x2="{dx}" y2="{dy-RY-2}" stroke="#222" stroke-width="1.3" stroke-dasharray="7 5" marker-end="url(#open)"/>')
o.append(f'<text x="{cx+10}" y="{(cy+dy)/2+5}" font-size="15" font-style="italic">«include»</text>')
for u,(cx,cy,label) in UC.items():
    o.append(f'<ellipse cx="{cx}" cy="{cy}" rx="{RX}" ry="{RY}" fill="#fff" stroke="#222" stroke-width="1.5"/>')
    o.append(f'<text x="{cx}" y="{cy+6}" font-size="16" text-anchor="middle">{label}</text>')
for name,(ax,ay) in ACT.items():
    o.append(f'<g stroke="#222" stroke-width="2" fill="none"><circle cx="{ax}" cy="{ay-42}" r="13"/><line x1="{ax}" y1="{ay-29}" x2="{ax}" y2="{ay+8}"/><line x1="{ax-20}" y1="{ay-16}" x2="{ax+20}" y2="{ay-16}"/><line x1="{ax}" y1="{ay+8}" x2="{ax-16}" y2="{ay+34}"/><line x1="{ax}" y1="{ay+8}" x2="{ax+16}" y2="{ay+34}"/></g>')
    o.append(f'<text x="{ax}" y="{ay+56}" font-size="16" font-weight="bold" text-anchor="middle">{name}</text>')
o.append('</svg>')
out=pathlib.Path(sys.argv[1]);out.write_text('\n'.join(o),encoding='utf-8');print(out)
