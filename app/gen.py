# Генератор watchface.xml. Холст 480x480 = пиксели Watch Ultra 1:1
import math, re
S=480/450
KH,KM,KL=1.25,1.07,1.5          # вылет: плоскости часов, минуты, секунды
STEP,GAP,AOD_ALPHA=4,2,255      # AOD: сетка гашения (горит 25%), яркость
BG,BLUE,YEL,INK,GREY=[f"[CONFIGURATION.pal.{i}]" for i in range(5)]; RED='#E0322E'
AOD={'o':'#000000','b':'#2C5C9E','y':'#A87D18','i':'#8D8980','g':'#55555E'}
LIT={'o':BG,'b':BLUE,'y':YEL,'i':INK,'g':GREY}
def T(x,y,k): return 240+(x-225)*S*k, 240+(y-225)*S*k
# часы: "c cx cy r цвет op" или "цвет op x0 y0 x1 y1 x2 y2" (три угла прямоугольника)
H=[
"""b95 215 115 315 115 315 215|c 272 168 42 y96|i94 110 275 245 192 268 228|g88 272 88 372 88 372 168|i90 172 96 235 96 235 168|y90 272 202 358 202 358 288|b90 86 204 176 148 196 180|i90 212 262 292 262 292 342|b88 315 132 392 132 392 186|g90 145 168 215 168 215 222|y92 242 64 292 64 292 115|g88 92 312 195 248 210 272""",
"""c 168 276 62 i95|y94 106 214 230 214 230 276|b92 168 92 230 92 230 368|g90 62 276 312 276 312 318|c 168 276 26 y98|i92 230 145 365 145 365 204|g88 82 135 168 135 168 214|y90 230 276 346 276 346 352|b90 295 92 385 92 385 145|b90 102 318 168 318 168 382|g88 312 204 398 204 398 295|i92 132 68 230 68 230 92""",
"""g78 78 78 242 78 242 362|b94 242 78 378 78 378 225|y94 302 225 378 225 378 362|i95 242 288 302 288 302 362|c 242 225 38 y98|i92 145 142 242 142 242 225|b90 105 225 198 225 198 318|g94 242 225 302 225 302 288|y90 198 225 242 225 242 288|i88 302 126 358 126 358 225|y88 92 102 162 102 162 186|c 242 225 14 i98"""]

def part(x,y,w,h,body,extra=''):
    return f'<PartDraw x="{round(x)}" y="{round(y)}" width="{round(w)}" height="{round(h)}"{extra}>{body}</PartDraw>'
def when(cond,a): return f'<Transform target="alpha" value="{cond} ? {a} : 0"/>'
def fill(c): return f'<Fill color="{c}"/>'
def line(a,b,col,th,src,i,al):
    st=f'<Line startX="{a[0]:.1f}" startY="{a[1]:.1f}" endX="{b[0]:.1f}" endY="{b[1]:.1f}"><Stroke color="{col}" thickness="{th}"/></Line>'
    return part(0,0,480,480,when(f'[{src}] &gt; {i}',al)+st,' alpha="0"')

def hours(c,pal):
    if c>2: return new_hours(c,pal)
    out=[]
    for n,s in enumerate(H[c].split('|'),1):
        t=s.split()
        if t[0]=='c':
            x,y=T(float(t[1]),float(t[2]),KH); r=float(t[3])*S*KH
            col,op=t[4][0],int(t[4][1:])
            box=(x-r,y-r,2*r,2*r); tag='Ellipse'; rot=''
        else:
            col,op=t[0][0],int(t[0][1:]); v=list(map(float,t[1:]))
            a,b,d=[T(v[i],v[i+1],KH) for i in (0,2,4)]
            w,h=math.dist(a,b),math.dist(b,d)
            cx,cy=(a[0]+d[0])/2,(a[1]+d[1])/2
            ang=math.degrees(math.atan2(b[1]-a[1],b[0]-a[0]))
            box=(cx-w/2,cy-h/2,w,h); tag='Rectangle'
            rot=f' pivotX="0.5" pivotY="0.5" angle="{ang:.1f}"'
        shape=f'<{tag} x="0" y="0" width="{box[2]:.1f}" height="{box[3]:.1f}">{fill(pal[col])}</{tag}>'
        out.append(part(*box,when(f'[HOUR_1_12] &gt;= {n}',round(op*2.55))+shape,rot+' alpha="0"'))
    return ''.join(out)

def minute(c,i):
    if c>2: return new_minute(c,i)
    k=i-30; f=i%5==0
    if c==0:
        if i<30: x=68+i*5.2; a,b=(x,116),(x,152+i%5*7); col=INK if f else GREY
        else: y=252+k*3.8; a,b=(296,y),(384-k%5*9,y); col=BLUE if f else INK
    elif c==1:
        if i<30: y=92+i*5.6; a,b=(248,y),(286+i%5*8,y); col=INK if f else GREY
        else: x=236+k*5.2; a,b=(x,362),(x,392-k%4*6); col=BLUE if f else INK
    else:
        if i<30: x=88+i*5; a,b=(x,330),(x,356-i%5*4.5); col=INK
        else: y=90+k*4.3; a,b=(252,y),(294-k%5*6,y); col=INK
    return T(*a,KM),T(*b,KM),col,(3.2 if f else 1.8)

def second(c,i):
    if c>2: return new_second(c,i)
    k=i-36
    if c==0:
        if i<36:
            sh=(i-18)*5.2; x,y=72+sh*.55,345+sh*.82
            mx,my=x+141,y-93.5
            return T(mx-141*KL,my+93.5*KL,KM),T(mx+141*KL,my-93.5*KL,KM)
        a=math.radians(-30+k*5.4); f,r0,r1=(272,168),14,(115+k%4*18)*KL
    elif c==1:
        if i<30: x=T(78+i*8.2,0,KM)[0]; return (x,0),(x,480)
        y=T(0,92+(i-30)*8.8,KM)[1]; return (0,y),(480,y)
    else:
        a=math.radians(i*6-90); f,r0,r1=(242,225),(18 if i%10==0 else 42),(132+i%6*14)*KL
    return tuple(T(f[0]+math.cos(a)*r,f[1]+math.sin(a)*r,KM) for r in (r0,r1))

CY=[420,46,420,420,420,240]
def new_hours(c,pal):
    out=[]
    def add(n,box,col,shape):
        out.append(part(*box,when(f'[HOUR_1_12] &gt;= {n}',242)+shape,' alpha="0"'))
    def prim(tag,w,h,col): return f'<{tag} x="0" y="0" width="{w}" height="{h}">{fill(pal[col])}</{tag}>'
    if c==3:
        d="300,180,72,b 300,180,36,y 155,290,56,i 350,320,40,g 140,150,34,y 245,330,26,b 155,290,20,g 410,235,22,i 215,95,20,b 80,230,18,y 228,232,24,y 395,120,14,i"
        for n,t in enumerate(d.split(),1):
            x,y,r,col=t.split(','); x,y,r=int(x),int(y),int(r)
            add(n,(x-r,y-r,2*r,2*r),col,prim('Ellipse',2*r,2*r,col))
    elif c==4:
        for i in range(12):
            h=50+i*20; col='byig'[i%4]
            add(i+1,(42+i*33,380-h,30,h),col,prim('Rectangle',30,h,col))
    else:
        d="11q2b 22q0y 21h0i 12d0g 10q1y 23h2b 31q3i 02s0b 20d0y 13q1g 01h1i 32q0b"
        for n,t in enumerate(d.split(),1):
            x,y=40+int(t[0])*100+2,40+int(t[1])*100+2; kind,r,col=t[2],int(t[3]),t[4]; z=96
            if kind=='s': sh=prim('Rectangle',z,z,col)
            elif kind=='d': sh=prim('Ellipse',z,z,col)
            else:
                if kind=='q': cx,cy=[(0,z),(0,0),(z,0),(z,z)][r]; dia=z; a=r*90
                else: cx,cy=[(48,z),(0,48),(48,0),(z,48)][r]; dia=48; a=[-90,0,90,180][r]
                sh=(f'<Arc centerX="{cx}" centerY="{cy}" width="{dia}" height="{dia}" startAngle="{a}" endAngle="{a+(90 if kind=="q" else 180)}">'
                    f'<Stroke color="{pal[col]}" thickness="{dia}" cap="BUTT"/></Arc>')
            add(n,(x,y,z,z),col,sh)
    return ''.join(out)
def new_minute(c,i):
    f=i%5==0; col=INK
    if c==3:
        x=150+i%30*6; y=38 if i<30 else 362; a,b=(x,y),(x,y+(26 if f else 18))
    elif c==4:
        x=80 if i<30 else 150; y=70+i%30*5.6; a,b=(x,y),(x+(54 if f else 44),y)
    else:
        q=i//15; x=76+i%15*4.5; y0,y1=90,134
        if q&1: x=480-x
        if q&2: y0,y1=390,346
        a,b=(x,y0),(x,y1)
    return a,b,col,(3.2 if f else 1.8)
def new_second(c,i):
    if c==3:
        t=math.radians(i*6-90)
        return tuple((240+240*math.cos(u),240+240*math.sin(u)) for u in (t,t+math.radians(110)))
    if c==4:
        t=math.radians(88+i*1.7)
        return (390,110),(390+460*math.cos(t),110+460*math.sin(t))
    v=140+i*11.6
    return (v,0),(v-480,480)
def plate(c,w,h,col,al):
    return part((480-w)/2,CY[c]-h/2,w,h,f'<RoundRectangle x="0" y="0" width="{w}" height="{h}" cornerRadiusX="{h//2}" cornerRadiusY="{h//2}">{fill(col)}</RoundRectangle>',f' alpha="{al}"')
def clock(c,fmt,color,size):
    h=size+20
    return (f'<DigitalClock x="100" y="{CY[c]-h//2}" width="280" height="{h}"><TimeText format="{fmt}" hourFormat="SYNC_TO_DEVICE" align="CENTER" x="0" y="0" width="280" height="{h}">'
            f'<Font family="bauhaus_digits" size="{size}" color="{color}"/></TimeText></DigitalClock>')
# Режим 24: фигуры 13..24 — второй, малый масштаб
# Созвездия: якорь + спутники, радиус падает 0.78^k, угол — золотой (137.5)
def cl(cx,cy,r0,th0,col0,shape0,n=6,R=None):
    out=[]; sh=['Ellipse','Rectangle','Diamond']
    for k in range(n):
        if R is None: r=r0*0.78**k; d=0 if k==0 else r0+r+3
        else: r=r0*0.82**k; d=R+r+3
        t=math.radians(th0+k*137.5); z=2*r; kind=sh[(k+shape0)%3]
        tag,ang=('Ellipse',0) if kind=='Ellipse' else ('Rectangle',45 if kind=='Diamond' else 0)
        if kind!='Ellipse': z*=.85
        out.append((cx+d*math.cos(t),cy+d*math.sin(t),max(z,16),tag,ang,'ybig'[(k+col0)%4]))
    return out
def inter(a,b): return [e for p in zip(a,b) for e in p]
SP={0:inter(cl(370,222,30,200,0,0),cl(112,322,24,-30,2,2)),
    1:inter(cl(360,165,30,160,1,1),cl(100,205,24,20,3,0)),
    3:inter(cl(300,180,22,-60,1,0,R=72),cl(155,290,22,100,2,1,R=56)),
    4:inter(cl(318,100,28,200,0,0),cl(90,262,22,-40,2,1))}
def extras(c,pal):
    L=[]
    for k in range(12):
        col='ybig'[k%4]; tag='Ellipse'; ang=0
        if c in SP: x,y,z,tag,ang,col=SP[c][k]
        elif c==0:
            q=1 if k%2==0 else -1; x,y,z=92+k*27+30*q,372-k*26+31*q,44-k*2
            if k%2: tag,ang,z='Rectangle',45,z*.8
        elif c==1:
            j=k%6; tag='Rectangle' if k%3 else 'Ellipse'
            x,y,z=(428,140+j*38,20+j*3.6) if k<6 else (350-j*42,430,38-j*3.6)
        elif c==2:
            t=math.radians(k*137.5); r=36+k*15
            x,y,z=263+r*math.cos(t),240+r*math.sin(t),20+k*2.2
        elif c==3:
            t=math.radians(k*30-90); x,y,z=240+200*math.cos(t),240+140*math.sin(t),(36,22,28)[k%3]
        elif c==4:
            z=(30,20,26)[k%3]; x,y=57+k*33,322-k*20-z/2
        else:
            col_,row=[(1,1),(2,2),(2,1),(1,2),(1,0),(2,3),(3,1),(0,2),(2,0),(1,3),(0,1),(3,2)][k]
            x,y,z=90+col_*100,90+row*100,(56,30,44)[k%3]
            col={'b':'y','y':'i','i':'b','g':'y'}['byigybibygib'[k]]
            if k%3: tag,ang='Rectangle',45 if k%3==1 else 0
            if k%3: z*=.8
        z=round(z)
        shape=f'<{tag} x="0" y="0" width="{z}" height="{z}">{fill(pal[col])}<Stroke color="{pal["o"]}" thickness="4"/></{tag}>'
        L.append(part(x-z/2,y-z/2,z,z,when(f'[HOUR_1_24] &gt;= {13+k}',255)+shape,f' pivotX="0.5" pivotY="0.5" angle="{ang}" alpha="0"'))
    return ''.join(L)
# Настройки не вкладываются: 12/24 проверяется выражением
S1,S0='[CONFIGURATION.sys] == &quot;1&quot;','[CONFIGURATION.sys] == &quot;0&quot;'
def figs(c,pal):
    h=re.sub(r'value="\[HOUR_1_12\] &gt;= (\d+)',lambda m:f'value="({S1} &amp;&amp; [HOUR_1_24] &gt;= {m[1]}) || ({S0} &amp;&amp; [HOUR_1_12] &gt;= {m[1]})',hours(c,pal))
    return h+extras(c,pal).replace('value="[HOUR_1_24]',f'value="{S1} &amp;&amp; [HOUR_1_24]')
def digits(*a): return clock(*a)
def dg(body): return f'<Group name="dg" x="0" y="0" width="480" height="480"><Transform target="alpha" value="[CONFIGURATION.digits] == &quot;TRUE&quot; ? 255 : 0"/>{body}</Group>'
def switch(fn):
    return '<ListConfiguration id="comp">'+''.join(
        f'<ListOption id="{c}"><Group name="c{c}" x="0" y="0" width="480" height="480">{fn(c)}</Group></ListOption>' for c in range(6))+'</ListConfiguration>'

lit=switch(lambda c: figs(c,LIT)+dg(plate(c,240,54,BG,215))
    +''.join(line(*minute(c,i)[:2],minute(c,i)[2],minute(c,i)[3],'MINUTE',i,230) for i in range(59))
    +''.join(line(*second(c,i),RED,2.4 if i%10==0 else 1.3,'SECOND',i,245 if i%10==0 else 215) for i in range(59))
    +dg(digits(c,'hh:mm:ss',INK,54)))
grid=''.join(f'<Line startX="{a}" startY="{b}" endX="{d}" endY="{e}"><Stroke color="#000000" thickness="{GAP}"/></Line>'
    for p in range(GAP//2,480,STEP) for a,b,d,e in ((p,0,p,480),(0,p,480,p)))
aod=(switch(lambda c: figs(c,AOD))+part(0,0,480,480,grid)
    +switch(lambda c: dg(plate(c,204,60,'#000000',255))+''.join(line(*minute(c,i)[:2],'#77736C' if i%5 else '#B0ACA2',2,'MINUTE',i,255) for i in range(59))+dg(digits(c,'hh:mm','#C9C5BB',70))))

pals=[("AMOLED Баухаус","#101012 #225EA8 #EBB11E #ECE7DC #383840"),
      ("Бумага Баухаус","#F4EFE4 #1B4D89 #E5A91A #141416 #C8C1B4"),
      ("Супрематизм","#000000 #3552A8 #F2C200 #F5F5F2 #4A4A4E"),
      ("Дессау","#10201E #2F7F84 #D98E2B #EDE3CE #3B4C48")]
comps=["Диагональный противовес","Асимметричный узел","Модульная спираль","Орбиты Кандинского","Лестница Баухауса","Двенадцать модулей"]
def group(name,alpha,amb,body):
    return f'<Group name="{name}" x="0" y="0" width="480" height="480" alpha="{alpha}"><Variant mode="AMBIENT" target="alpha" value="{amb}"/>{body}</Group>'
opts=''.join(f'<ListOption id="{i}" displayName="c{i}"/>' for i in range(6))
cols=''.join(f'<ColorOption id="{i}" displayName="p{i}" colors="{v}"/>' for i,(_,v) in enumerate(pals))
xml=('<?xml version="1.0" encoding="utf-8"?><WatchFace width="480" height="480">'
 '<Metadata key="CLOCK_TYPE" value="DIGITAL"/><Metadata key="PREVIEW_TIME" value="10:28:42"/>'
 f'<UserConfigurations><ListConfiguration id="comp" displayName="comp" defaultValue="0">{opts}</ListConfiguration>'
 '<ListConfiguration id="sys" displayName="sys" defaultValue="0"><ListOption id="0" displayName="s0"/><ListOption id="1" displayName="s1"/></ListConfiguration>'
 '<BooleanConfiguration id="digits" displayName="digits" defaultValue="TRUE"/>'
 f'<ColorConfiguration id="pal" displayName="pal" defaultValue="0">{cols}</ColorConfiguration></UserConfigurations>'
 '<Scene backgroundColor="#000000">'
 +group('lit',255,0,part(0,0,480,480,f'<Rectangle x="0" y="0" width="480" height="480">{fill(BG)}</Rectangle>')+lit)
 +group('aod',0,AOD_ALPHA,aod)+'</Scene></WatchFace>')

import os; os.chdir(os.path.dirname(os.path.abspath(__file__)))
R='src/main/'
def w(p,s): open(p,'w',encoding='utf-8').write(s)
w(R+'res/raw/watchface.xml',xml)
strings={'app_name':'Bauhaus Time','comp':'Композиция','pal':'Палитра',**{f'c{i}':n for i,n in enumerate(comps)},**{f'p{i}':n for i,(n,_) in enumerate(pals)}}
strings.update(digits='Цифры времени',sys='Часы фигурами',s0='12 фигур',s1='24 фигуры')
w(R+'res/values/strings.xml','<resources>'+''.join(f'<string name="{k}">{v}</string>' for k,v in strings.items())+'</resources>')
w(R+'res/xml/watch_face_info.xml','<WatchFaceInfo><Preview value="@drawable/preview"/><Editable value="true"/></WatchFaceInfo>')
w(R+'res/drawable/preview.xml','<vector xmlns:android="http://schemas.android.com/apk/res/android" android:width="480dp" android:height="480dp" android:viewportWidth="450" android:viewportHeight="450">'
 +''.join(f'<path android:fillColor="{c}" android:pathData="{d}"/>' for c,d in [('#101012','M225,0a225,225 0,1 0,0.1 0z'),('#225EA8','M213,88h125v125h-125z'),('#EBB11E','M284,101a53,53 0,1 0,0.1 0z'),('#ECE7DC','M81,288L250,184L279,229L110,333z')])+'</vector>')
w(R+'AndroidManifest.xml','''<manifest xmlns:android="http://schemas.android.com/apk/res/android">
  <uses-feature android:name="android.hardware.type.watch"/>
  <application android:label="@string/app_name" android:icon="@drawable/preview" android:hasCode="false">
    <meta-data android:name="com.google.android.wearable.standalone" android:value="true"/>
    <property android:name="com.google.wear.watchface.format.version" android:value="2"/>
  </application>
</manifest>''')
w('build.gradle.kts','''import java.util.Properties

plugins { id("com.android.application") }

// Release signing: secrets live in keystore.properties (git-ignored) next to settings.gradle.kts
val ks = Properties().apply {
    val f = rootProject.file("keystore.properties")
    if (f.exists()) f.inputStream().use { load(it) }
}

android {
    namespace = "com.bauhaustime.face"
    compileSdk = 35
    defaultConfig { applicationId = "com.bauhaustime.face"; minSdk = 34; targetSdk = 35; versionCode = 8; versionName = "1.0.0" }
    signingConfigs {
        create("release") {
            if (ks.containsKey("storeFile")) {
                storeFile = file(ks["storeFile"] as String)
                storePassword = ks["storePassword"] as String
                keyAlias = ks["keyAlias"] as String
                keyPassword = ks["keyPassword"] as String
            }
        }
    }
    buildTypes {
        release {
            if (ks.containsKey("storeFile")) signingConfig = signingConfigs.getByName("release")
        }
    }
    lint { checkReleaseBuilds = false }
}
''')
