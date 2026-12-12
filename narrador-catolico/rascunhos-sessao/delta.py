import math
def rgb(h): h=h.lstrip('#'); return tuple(int(h[i:i+2],16) for i in (0,2,4))
def lab(h):
    r,g,b=[c/255 for c in rgb(h)]
    f=lambda c: c/12.92 if c<=0.04045 else ((c+0.055)/1.055)**2.4
    r,g,b=f(r),f(g),f(b)
    X=(0.4124*r+0.3576*g+0.1805*b)/0.95047;Y=0.2126*r+0.7152*g+0.0722*b;Z=(0.0193*r+0.1192*g+0.9505*b)/1.08883
    g_=lambda t: t**(1/3) if t>0.008856 else 7.787*t+16/116
    fx,fy,fz=g_(X),g_(Y),g_(Z)
    return (116*fy-16,500*(fx-fy),200*(fy-fz))
def de(a,b): return math.dist(lab(a),lab(b))
groups={
"red":["#B71C1C","#C8302B","#D0312D","#B3261E","#9E1B1B","#A3171E","#D7262E","#8E1218","#961612"],
"gold":["#C9A227","#F2C94C","#F2C14E","#EBCB86","#A8832E","#B79A5E","#C9952C","#F2A900","#E9C987","#B98B3E","#B08A48"],
"goldmuted":["#8A7550","#6E5A3A","#5A4520"],
"cream":["#F6EBD3","#FFF8EC","#FFF4EC","#FBF6E8","#FFFDF4","#FFFDF3","#F7F3E8","#FBFAF5","#E8DCC4","#F7F5F1","#F7ECCF"],
"ink":["#1A1A1A","#141210","#1A1208","#2A1E10","#1A1410","#1B1B1B","#2A1B08","#2E1C08","#3A2A08","#141414","#1C1C1E","#2C2C2C","#141018","#0B0906"],
"lightred":["#FF8A80","#E06A5A","#FF7A66","#E58C8C","#FF4A3A"],
"grey":["#E9E9E9","#E8E8E8","#D9D9D9","#DADADF","#CFCFCF"],
}
for g,l in groups.items():
    print("==",g)
    ref=l[0]
    for a in l:
        near=sorted(((de(a,b),b) for b in l if b!=a))[:2]
        print(a, "dE vs", ref, round(de(a,ref),1), " nearest:", ", ".join(f"{b} {d:.1f}" for d,b in near))
