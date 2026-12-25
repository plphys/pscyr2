"""pscyr2 Type1 (+T2A tfm kerning) -> OTF for LuaLaTeX. args: pfb tfm out.otf Style"""
import sys, re, subprocess
from fontTools.t1Lib import T1Font
from fontTools.fontBuilder import FontBuilder
from fontTools.pens.t2CharStringPen import T2CharStringPen
from fontTools.pens.boundsPen import BoundsPen
from fontTools.pens.transformPen import TransformPen
from fontTools.feaLib.builder import addOpenTypeFeaturesFromString
from fontTools import agl
src, tfm, dst, style = sys.argv[1:5]
t1=T1Font(src); t1.parse(); cs=t1["CharStrings"]
names=['.notdef']+[n for n in cs.keys() if n!='.notdef']
def bounds(n):
    bp=BoundsPen(cs); cs[n].draw(bp); return bp.bounds
cmap={}; charstrings={}; metrics={}
for n in names:
    g=cs[n]; b=bounds(n); pen=T2CharStringPen(g.width,None); g.draw(pen)
    charstrings[n]=pen.getCharString()
    metrics[n]=(round(g.width), round(b[0]) if b else 0)
    u=agl.toUnicode(n)
    if len(u)==1: cmap.setdefault(ord(u),n)
# composed umlauts
dx0,dy0,dx1,dy1=bounds('dieresis'); dw=(dx0+dx1)/2
xh=bounds('x')[3]; capH=bounds('H')[3]
for base,new,u in [('a','adieresis',0xe4),('o','odieresis',0xf6),('u','udieresis',0xfc),
                   ('A','Adieresis',0xc4),('O','Odieresis',0xd6),('U','Udieresis',0xdc)]:
    w=cs[base].width; b=bounds(base); cx=(b[0]+b[2])/2
    lift = 0 if base.islower() else capH-xh
    pen=T2CharStringPen(w,None); cs[base].draw(pen)
    cs['dieresis'].draw(TransformPen(pen,(1,0,0,1,cx-dw,lift)))
    charstrings[new]=pen.getCharString(); metrics[new]=(round(w),round(b[0])); cmap[u]=new; names.append(new)
# kerning from tfm (T2A)
enc=[]
for tok in re.findall(r'/([^\s\[\]/]+)', open(subprocess.check_output(['kpsewhich','t2a.enc'],text=True).strip()).read().split('[',1)[1].split(']')[0]):
    enc.append(tok)
pl=subprocess.check_output(['tftopl',tfm],text=True,stderr=subprocess.DEVNULL)
def code(t,v): return ord(v) if t=='C' else int(v,8)
lig=pl.split('(LIGTABLE',1)[1]
pairs={}; labels=[]; inrule=False
for line in lig.splitlines():
    m=re.match(r'\s*\((LABEL|KRN|STOP|LIG|SKIP)\s*([^\s)]*)\s*([^\s)]*)\s*(?:R\s*([-0-9.]+))?',line)
    if not m:
        if line.strip()==')': break
        continue
    k=m.group(1)
    if k=='LABEL':
        if inrule: labels=[]; inrule=False
        labels.append(code(m.group(2),m.group(3)))
    elif k=='KRN':
        inrule=True; r=code(m.group(2),m.group(3)); val=round(float(m.group(4))*1000)
        for l in labels:
            a,b=enc[l],enc[r]
            if a in charstrings and b in charstrings and val: pairs[(a,b)]=val
    elif k=='STOP': labels=[]; inrule=False
    else: inrule=True
# extend kerning to umlauts
for (a,b),v in list(pairs.items()):
    for base,new in [('a','adieresis'),('o','odieresis'),('u','udieresis'),('A','Adieresis'),('O','Odieresis'),('U','Udieresis')]:
        if a==base: pairs.setdefault((new,b),v)
        if b==base: pairs.setdefault((a,new),v)
fea="languagesystem DFLT dflt;\nlanguagesystem latn dflt;\nlanguagesystem cyrl dflt;\nfeature kern {\n"+"".join(f"  pos {a} {b} {v};\n" for (a,b),v in pairs.items())+"} kern;\n"
ligs=[("f f i","ffi"),("f f l","ffl"),("f f","ff"),("f i","fi"),("f l","fl")]
fea+="feature liga {\n"+"".join(f"  sub {s} by {g};\n" for s,g in ligs if g in charstrings)+"} liga;\n"
fb=FontBuilder(1000,isTTF=False); fb.setupGlyphOrder(names); fb.setupCharacterMap(cmap)
fam="Academy PSCyr2"
fb.setupCFF("AcademyPSCyr2-"+style,{"FullName":fam+" "+style},charstrings,{})
fb.setupHorizontalMetrics(metrics); fb.setupHorizontalHeader(ascent=900,descent=-250)
fb.setupNameTable({"familyName":fam,"styleName":style})
fb.setupOS2(sTypoAscender=900,sTypoDescender=-250,usWinAscent=970,usWinDescent=260,sxHeight=round(xh),sCapHeight=round(capH),
            fsSelection={"Regular":0x40,"Italic":0x01,"Bold":0x20}[style])
fb.font['head'].macStyle={"Regular":0,"Italic":2,"Bold":1}[style]
fb.setupPost(italicAngle=-12 if style=="Italic" else 0)
addOpenTypeFeaturesFromString(fb.font,fea); fb.save(dst)
print(dst,len(cmap),'kern pairs',len(pairs))
