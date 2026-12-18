# Векторный шрифт цифр: круги, брусья, клинья
import math, os
from fontTools.fontBuilder import FontBuilder
from fontTools.pens.ttGlyphPen import TTGlyphPen
T=132
def P(*p): return list(p)
def R(a,b,c,d): return P((a,b),(c,b),(c,d),(a,d))
def A(x,y,r,a,b,t=T):
    if b-a>180: m=(a+b)/2; return A(x,y,r,a,m,t)+A(x,y,r,m,b,t)
    q=lambda rr,d:(x+rr*math.cos(math.radians(d)),y+rr*math.sin(math.radians(d)))
    s=[a+(b-a)*i/24 for i in range(25)]
    return [[q(r,d) for d in s]+[q(max(r-t,0),d) for d in s[::-1]]]
six=A(300,240,240,0,360)+[R(60,240,192,460)]+A(300,460,240,50,180)
G={'zero':A(300,460,240,0,180)+A(300,240,240,180,360)+[R(60,240,192,460),R(408,240,540,460)],
 'one':[R(300,0,440,700),P((110,510),(300,700),(300,510))],
 'two':A(300,460,240,0,180)+[P((60,132),(390,470),(540,470),(240,132)),R(60,0,540,132)],
 'three':A(300,500,200,-90,155)+A(300,210,210,-155,90),
 'four':[R(360,0,492,700),R(60,160,540,292),P((60,292),(360,700),(492,700),(220,292))],
 'five':[R(100,568,520,700),R(100,330,232,700)]+A(295,235,235,-145,128),
 'six':six,'seven':[R(60,568,540,700),P((90,0),(390,700),(540,700),(240,0))],
 'eight':A(300,500,200,0,360)+A(300,215,215,0,360),
 'nine':[[(600-x,700-y) for x,y in c] for c in six],
 'colon':A(130,190,72,0,360,72)+A(130,510,72,0,360,72)}
def glyph(cs):
    pen=TTGlyphPen(None)
    for c in cs:
        area=sum(a[0]*b[1]-b[0]*a[1] for a,b in zip(c,c[1:]+c[:1]))
        pts=[(round(x),round(y)) for x,y in (c[::-1] if area>0 else c)]
        pen.moveTo(pts[0]); [pen.lineTo(p) for p in pts[1:]]; pen.closePath()
    return pen.glyph()
names=['.notdef']+list(G)
fb=FontBuilder(1000,isTTF=True); fb.setupGlyphOrder(names)
fb.setupCharacterMap({**{48+i:n for i,n in enumerate(list(G)[:10])},58:'colon'})
fb.setupGlyf({n:glyph(G.get(n,[])) for n in names})
fb.setupHorizontalMetrics({n:(260 if n=='colon' else 600,0) for n in names})
fb.setupHorizontalHeader(ascent=750,descent=-50)
fb.setupNameTable({'familyName':'Bauhaus Digits','styleName':'Regular'})
fb.setupOS2(sTypoAscender=750,sTypoDescender=-50,usWinAscent=750,usWinDescent=50); fb.setupPost()
os.makedirs('src/main/res/font',exist_ok=True); fb.save('src/main/res/font/bauhaus_digits.ttf')
