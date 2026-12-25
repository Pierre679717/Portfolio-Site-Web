import numpy as np, cv2
OUT='assets/img/'  # lancer depuis la racine du projet : python3 tools/paint.py
def noise(h,w,cell,rng,oct=4):
    a=np.zeros((h,w),np.float32);amp=1;t=0
    for o in range(oct):
        c=max(2,cell/2**o); g=rng.random((int(h/c)+3,int(w/c)+3)).astype(np.float32)
        a+=amp*cv2.resize(g,(w,h),interpolation=cv2.INTER_CUBIC);t+=amp;amp*=.55
    return a/t-.5
class P:
    def __init__(s,w,h,seed=1,paper=(250,247,241)):
        s.w,s.h=w,h;s.r=np.random.default_rng(seed)
        s.a=np.zeros((h,w,3),np.float32);s.paper=np.array(paper,np.float32)/255
        g=s.r.random((h,w)).astype(np.float32)-.5
        s.tooth=cv2.GaussianBlur(g,(0,0),1.1)*3.2+cv2.GaussianBlur(g,(0,0),2.6)*4
        s.yy,s.xx=np.mgrid[0:h,0:w].astype(np.float32)
    def mask(s,polys=(),cut=(),ell=(),cutell=()):
        m=np.zeros((s.h,s.w),np.uint8)
        f=lambda p:[np.int32(np.array(p)*16)]
        for p in polys: cv2.fillPoly(m,f(p),255,cv2.LINE_AA,4)
        for (x,y,a,b,t) in ell: cv2.ellipse(m,(int(x),int(y)),(int(a),int(b)),t,0,360,255,-1,cv2.LINE_AA)
        for p in cut: cv2.fillPoly(m,f(p),0,cv2.LINE_AA,4)
        for (x,y,a,b,t) in cutell: cv2.ellipse(m,(int(x),int(y)),(int(a),int(b)),t,0,360,0,-1,cv2.LINE_AA)
        return m.astype(np.float32)/255
    def wash(s,m,rgb,d=1,wob=5,edge=.55,vary=.8,cell=160,soft=.8,gran=.35,grad=None):
        n1=noise(s.h,s.w,70,s.r)*wob*4;n2=noise(s.h,s.w,70,s.r)*wob*4
        n1+=noise(s.h,s.w,14,s.r,2)*wob;n2+=noise(s.h,s.w,14,s.r,2)*wob
        m=cv2.remap(m,s.xx+n1,s.yy+n2,cv2.INTER_LINEAR)
        if soft>.3:m=cv2.GaussianBlur(m,(0,0),soft)
        bl=cv2.GaussianBlur(m,(0,0),5+soft)
        e=np.clip(m-bl,0,1)*1.6
        den=m*(1+vary*2*noise(s.h,s.w,cell,s.r,5))+edge*e*m
        den*=1+gran*s.tooth
        if grad is not None:den*=grad
        ab=-np.log(np.clip(np.array(rgb,np.float32)/255,.02,.995))
        s.a+=np.clip(den,0,3)[...,None]*d*ab
    def blooms(s,n,area,rgb,rmin=20,rmax=80,d=.25):
        for _ in range(n):
            x=s.r.uniform(area[0],area[2]);y=s.r.uniform(area[1],area[3]);r=s.r.uniform(rmin,rmax)
            s.wash(s.mask(ell=[(x,y,r,r*.8,0)]),rgb,d,wob=9,edge=1.4,soft=1.2)
    def save(s,name,q=84):
        im=s.paper*np.exp(-np.clip(s.a,0,4))*(1+.035*(s.tooth*np.clip(cv2.GaussianBlur(s.a.sum(2),(0,0),6)*5,0,1))[...,None])
        im=(np.clip(im,0,1)*255).astype(np.uint8)
        cv2.imwrite(OUT+name,im[...,::-1],[cv2.IMWRITE_WEBP_QUALITY,q])
BLUE=(104,143,176);DEEP=(52,86,122);BRICK=(205,120,92);ROSE=(224,160,140);OCH=(226,184,112);GREEN=(120,148,104);DARK=(70,66,84);TEAL=(88,146,146);PLUM=(140,98,128)
def arch(x0,x1,base,spring,top,n=40):
    c=(x0+x1)/2;r=(x1-x0)/2
    return [(x0,base),(x0,spring)]+[(c-r*np.cos(t),spring-(spring-top)*np.sin(t)) for t in np.linspace(0,np.pi,n)]+[(x1,spring),(x1,base)]
def fade(p,y0,y1): return np.clip((p.yy-y0)/(y1-y0),0,1)

def toulouse():
    W,H=2200,1100;p=P(W,H,7)
    # ciel : lavis larges, le papier reste visible en haut
    p.wash(p.mask([[(-60,300),(500,190),(1200,270),(1700,130),(2300,210),(2300,700),(-60,700)]]),BLUE,.42,wob=26,edge=.8,cell=420,soft=14,grad=1.15-fade(p,250,720)*.75)
    p.wash(p.mask([[(-60,480),(900,520),(2300,440),(2300,720),(-60,720)]]),ROSE,.5,wob=24,edge=.2,cell=300,soft=22)
    p.wash(p.mask([[(1350,430),(2300,360),(2300,560),(1500,560)]]),OCH,.3,wob=24,edge=.2,cell=300,soft=26)
    # rive et toits au loin
    sky=[(-40,690),(-40,632)]
    x=-40;r=p.r
    while x<2260:
        w=r.uniform(38,95);h=r.uniform(14,46);sky+=[(x,690-34-h),(x+w,690-34-h+r.uniform(-4,4))];x+=w
    sky+=[(2260,690)]
    p.wash(p.mask([sky]),(178,140,140),.55,wob=3,cell=120)
    # dome de la Grave et clocher
    p.wash(p.mask([[(1770,650),(1770,560),(1900,560),(1900,650)]],ell=[(1835,560,62,66,0)]),(150,150,150),.6,wob=2.5,cell=60)
    p.wash(p.mask([[(1822,500),(1826,455),(1844,455),(1848,500)],[(1833,455),(1835,420),(1837,455)]]),(120,125,130),.7,wob=1)
    p.wash(p.mask([[(420,650),(420,520),(432,520),(432,490),(444,490),(444,455),(458,410),(472,455),(472,490),(484,490),(484,520),(496,520),(496,650)]]),BRICK,.55,wob=2,cell=50)
    # Pont-Neuf : 7 arches inegales, ouvertures rondes au-dessus des piles
    piers=[60,330,620,950,1300,1610,1890,2140];pw=50;base=850
    def deck(x): return 575+((x-1120)/1160)**2*62
    top=[(x,deck(x)) for x in range(-80,2300,40)]
    body=[(-80,base)]+top+[(2280,base)]
    cuts=[];
    for a,b in zip(piers,piers[1:]):
        cuts.append(arch(a+pw/2,b-pw/2,base+30,790,deck((a+b)/2)+44))
    cuts+= [[(-90,base+30),(-90,760),(-20,680),(35,760),(35,base+30)],[(2165,base+30),(2165,770),(2220,700),(2290,690),(2290,base+30)]]
    ocs=[(x,deck(x)+92,21,27,0) for x in piers[1:-1]]
    m=p.mask([body],cuts,cutell=ocs)
    p.a*=1-.93*cv2.GaussianBlur(m,(0,0),1.5)[...,None]
    p.wash(m,(214,136,106),.95,wob=2.6,edge=.9,cell=120)
    p.wash(m,(196,132,104),.35,wob=3,edge=.3,cell=36)
    # parapet et piles en pierre claire, ombres sous les arches
    p.wash(p.mask([[(x,y-3) for x,y in top]+[(x,y+13) for x,y in top[::-1]]]),(150,86,78),.6,wob=1.5)
    for a,b in zip(piers,piers[1:]):
        c=(a+b)/2;R=(b-a-pw)/2;t=deck(c)+44
        out=arch(a+pw/2-9,b-pw/2+9,790,790,t-11);inn=arch(a+pw/2+3,b-pw/2-3,792,792,t+4)
        p.wash(p.mask([out],[inn]),(158,84,76),.55,wob=1.6)
        p.wash(p.mask([arch(a+pw/2,b-pw/2,base,790,t)],[arch(a+pw/2+34,b-pw/2+8,base+4,796,t+20)]),(110,80,96),.62,wob=2)
    for x in piers: p.wash(p.mask([[(x-31,base+8),(x-27,775),(x,742),(x+27,775),(x+31,base+8)]]),(170,104,88),.6,wob=2,cell=40)
    # la Garonne
    p.wash(p.mask([[(-60,845),(2300,845),(2300,1160),(-60,1160)]]),BLUE,.62,wob=5,edge=.6,cell=260,soft=2)
    p.wash(p.mask([[(-60,900),(2300,880),(2300,1160),(-60,1160)]]),DEEP,.34,wob=16,edge=.5,cell=300,soft=9)
    for a,b in zip(piers,piers[1:]):  # reflets
        y=858;c=(a+b)/2
        p.wash(p.mask([[(a-26,y),(a+26,y),(a+16,y+120),(a-14,y+128)]]),BRICK,.5,wob=9,soft=4,cell=60)
        p.wash(p.mask([[(a+20,y),(b-20,y),(c+R*.2,y+66),(c-R*.3,y+60)]]),(255,235,210),.3,wob=8,soft=5)
    for _ in range(46):
        x=p.r.uniform(-50,W);y=p.r.uniform(885,1090);l=p.r.uniform(50,230)*(y/950)
        p.wash(p.mask(ell=[(x,y,l,p.r.uniform(1.5,4),0)]),DEEP,p.r.uniform(.2,.5),wob=3,soft=.6)
    # le haut fond vers le papier de la page
    p.a*=(fade(p,40,330)**1.3)[...,None]
    p.save('pont-neuf.webp')

def luxembourg():
    W,H=2200,1000;p=P(W,H,12)
    p.wash(p.mask([[(-60,160),(700,260),(1500,120),(2300,240),(2300,620),(-60,620)]]),BLUE,.36,wob=28,edge=.7,cell=420,soft=16)
    p.wash(p.mask([[(-60,330),(2300,300),(2300,560),(-60,560)]]),OCH,.32,wob=26,edge=.2,cell=300,soft=26)
    # ville haute
    x=1500;pts=[(1500,520)]
    while x<2260:
        w=p.r.uniform(36,80);h=p.r.uniform(40,105);pts+=[(x,470-h),(x+w/2,470-h-p.r.uniform(8,30)),(x+w,470-h)];x+=w
    p.wash(p.mask([pts+[(2260,520)]]),(150,158,170),.55,wob=2.4,cell=90)
    p.wash(p.mask([[(1745,440),(1752,300),(1764,205),(1776,300),(1783,440)],[(1820,440),(1826,310),(1838,225),(1850,310),(1856,440)]]),(110,124,142),.6,wob=1.6)
    # vallee de la Petrusse
    p.wash(p.mask([[(-60,430),(260,470),(560,640),(900,860),(900,1060),(-60,1060)]]),GREEN,.7,wob=16,edge=.7,cell=130,soft=2)
    p.wash(p.mask([[(2300,440),(1960,480),(1640,650),(1300,870),(1300,1060),(2300,1060)]]),GREEN,.75,wob=16,edge=.7,cell=130,soft=2)
    p.wash(p.mask([[(-60,820),(700,790),(1100,900),(1500,800),(2300,830),(2300,1060),(-60,1060)]]),(92,128,104),.6,wob=18,edge=.6,cell=160,soft=3)
    STONE=(206,178,138)
    # pont Adolphe : une grande arche, deux plus petites, une galerie d'arcades
    dy=430
    body=[(150,dy),(2050,dy),(2050,640),(1800,900),(400,900),(150,640)]
    big=arch(650,1550,930,860,520,70);l=arch(330,600,930,760,560);r=arch(1600,1870,930,760,560)
    gal=[]
    for i in range(4):
        for s in(-1,1):
            cx=1100+s*(232+i*58);t=[492,496,502,510][i];d=abs(cx-1100)/450;bot=860-(860-520)*np.sqrt(max(0,1-d*d))-24
            if bot-t>16: gal.append(arch(cx-19,cx+19,bot,min(bot,t+19),t))
    m=p.mask([body],[big,l,r]+gal)
    p.a*=1-.93*cv2.GaussianBlur(m,(0,0),1.5)[...,None]
    p.wash(m,(222,196,156),.95,wob=2.4,edge=.9,cell=130);p.wash(m,(214,180,150),.3,wob=3,edge=.2,cell=34)
    p.wash(p.mask([[(130,dy-14),(2070,dy-14),(2070,dy+12),(130,dy+12)]]),(140,116,100),.6,wob=1.5)
    p.wash(p.mask([arch(630,1570,862,860,498,70)],[arch(656,1544,866,862,528,70)]),(150,116,98),.6,wob=1.6)
    p.wash(p.mask([big],[arch(700,1562,934,862,552,70)]),(110,92,104),.6,wob=2)
    for A in(l,r):
        x0,x1=A[0][0],A[-1][0];p.wash(p.mask([A],[arch(x0+34,x1+6,934,762,582)]),(110,92,104),.55,wob=2)
    for _ in range(75):
        x=p.r.choice([p.r.uniform(-20,640),p.r.uniform(1560,2220),p.r.uniform(0,2200)]);y=p.r.uniform(800,1000);R=p.r.uniform(24,66)
        p.wash(p.mask(ell=[(x,y,R,R*.85,0)]),[GREEN,(82,118,96),(170,160,96),(96,132,120)][p.r.integers(4)],p.r.uniform(.3,.7),wob=7,edge=1)
    p.a*=(fade(p,20,250)**1.3)[...,None]
    p.save('pont-adolphe.webp')

def ground(p,c1,c2):
    p.wash(p.mask([[(-80,-80),(p.w+80,-80),(p.w+80,p.h+80),(-80,p.h+80)]]),c1,.42,wob=20,edge=0,cell=420,soft=8)
    p.wash(p.mask([[(-80,p.h*.62),(p.w+80,p.h*.45),(p.w+80,p.h+80),(-80,p.h+80)]]),c2,.42,wob=34,edge=.15,cell=380,soft=60)
def bank():
    p=P(1500,1000,4);ground(p,BLUE,ROSE)
    p.wash(p.mask([[(350,300),(750,130),(1150,300)]],[[(470,280),(750,165),(1030,280)]]),DEEP,1,wob=4,cell=90)
    p.wash(p.mask([[(480,278),(750,168),(1020,278)]]),BLUE,.7,wob=4)
    p.wash(p.mask([[(370,312),(1130,312),(1130,352),(370,352)]]),DEEP,.8,wob=3)
    cols=[BRICK,PLUM,DEEP,TEAL,BRICK]
    for i in range(5):
        x=400+i*155
        p.wash(p.mask([[(x+10,392),(x+70,392),(x+74,742),(x+6,742)]]),cols[i],.85,wob=4,edge=1,cell=70)
        p.wash(p.mask([[(x+44,392),(x+70,392),(x+74,742),(x+48,742)]]),DARK,.35,wob=5,cell=60)
        p.wash(p.mask([[(x-6,362),(x+86,362),(x+74,392),(x+6,392)],[(x-6,772),(x+86,772),(x+76,744),(x+4,744)]]),cols[i],.7,wob=3)
    p.wash(p.mask([[(350,782),(1150,782),(1150,818),(350,818)]]),DEEP,.8,wob=3)
    p.wash(p.mask([[(300,828),(1200,828),(1200,868),(300,868)]]),(84,112,140),.8,wob=3)
    p.save('bankbridge.webp')
def graph():
    p=P(1200,800,9);ground(p,OCH,ROSE)
    N=[(230,560,88,BRICK),(560,270,104,DEEP),(930,480,92,TEAL),(330,190,38,PLUM),(800,150,46,OCH),(620,640,52,PLUM),(1060,220,30,BRICK),(110,300,26,TEAL)]
    for a,b in[(0,1),(1,2),(1,3),(1,4),(0,5),(5,2),(4,6),(3,7)]:
        A=np.array(N[a][:2],float);B=np.array(N[b][:2],float);n=np.array([-(B-A)[1],(B-A)[0]]);n=n/np.hypot(*n);M=(A+B)/2+n*26
        t=np.linspace(0,1,30)[:,None];c=(1-t)**2*A+2*t*(1-t)*M+t**2*B
        w=5 if a<3 and b<3 else 2.5
        p.wash(p.mask([np.vstack([c+n*w,(c-n*w*.6)[::-1]])]),DARK,.75,wob=1.6,cell=60)
    for x,y,r,c in N:
        p.wash(p.mask(ell=[(x,y,r,r*.96,0)]),c,.85,wob=5,edge=1.6,cell=60)
        p.wash(p.mask(ell=[(x+r*.2,y+r*.25,r*.6,r*.5,20)]),c,.45,wob=7,soft=6,cell=40)
    p.save('author-graph.webp')
def coffee():
    p=P(1200,800,21);ground(p,(170,190,180),OCH)
    p.wash(p.mask(ell=[(600,655,330,56,0)]),DEEP,.7,wob=4,edge=1.2,cell=100);p.wash(p.mask(ell=[(600,640,230,30,0)]),DEEP,.5,wob=4)
    p.wash(p.mask([[(890+95*np.cos(t)-55,445+88*np.sin(t)) for t in np.linspace(0,6.28,60)]],[[(885+58*np.cos(t)-55,442+52*np.sin(t)) for t in np.linspace(0,6.28,60)]]),BRICK,.9,wob=3,edge=1)
    cup=[(355,330),(845,330)]+[(845-60*t**2-105*max(0,t-.55)*2.2,330+300*t) for t in np.linspace(0,1,20)]
    cup+=[(1200-x,y) for x,y in cup[2:][::-1]]
    p.wash(p.mask([cup]),BRICK,1,wob=4,edge=1,cell=110);p.wash(p.mask([[(660,350),(845,340),(780,560),(690,632),(620,632)]]),PLUM,.35,wob=12,soft=16)
    p.wash(p.mask(ell=[(600,332,246,40,0)]),(250,230,205),.6,wob=2);p.wash(p.mask(ell=[(600,340,212,29,0)]),(92,58,46),.9,wob=3,cell=70)
    for x0 in(500,600,705):
        t=np.linspace(0,1,40);c=np.c_[x0+30*np.sin(t*6+x0),285-t*200];w=(12*np.sin(t*3.1)+3)[:,None]*[1,0]
        p.wash(p.mask([np.vstack([c-w,(c+w)[::-1]])]),DEEP,.32,wob=9,soft=5,edge=1)
    p.save('cofocus.webp')
def feather():
    p=P(1000,1250,33)
    t=np.linspace(0,1,140);A,M,B=np.array([250,1120.]),np.array([420,560.]),np.array([800,110.])
    c=((1-t)**2)[:,None]*A+(2*t*(1-t))[:,None]*M+(t**2)[:,None]*B
    d=np.gradient(c,axis=0);n=np.c_[-d[:,1],d[:,0]];n/=np.hypot(n[:,0],n[:,1])[:,None]
    v=np.clip((t-.2)/.8,0,1);w=(np.sin(np.pi*v**.8)**.75)
    for side,W,cl in((1,118,BLUE),(-1,150,DEEP)):
        for k in range(46):
            a=int(28+k*2.35);
            if a>136:break
            L=W*w[a]*p.r.uniform(.86,1.08);dirn=d[a]/np.hypot(*d[a])
            tip=c[a]+n[a]*side*L+dirn*L*.75;th=dirn*p.r.uniform(8,13)
            col=[cl,BLUE,DEEP,PLUM,BRICK if k<9 else TEAL][p.r.integers(5)]
            p.wash(p.mask([[c[a]-th,c[a]+n[a]*side*L*.55-th+dirn*L*.3,tip,c[a]+n[a]*side*L*.5+th+dirn*L*.36,c[a]+th]]),col,.42,wob=2.6,edge=.9,cell=60)
    h=(7*(1-t)+1.5)[:,None];p.wash(p.mask([np.vstack([c+n*h,(c-n*h)[::-1]])]),DARK,.9,wob=1,cell=80)
    # trait d'encre
    x=np.linspace(225,900,90);y=1140+16*np.sin((x-225)/62)*np.exp(-(x-225)/520);wd=3+4*np.abs(np.sin(x/47))
    p.wash(p.mask([np.r_[np.c_[x,y-wd],np.c_[x,y+wd][::-1]]]),(44,58,88),1,wob=1.5)
    p.wash(p.mask(ell=[(236,1140,17,14,0),(930,1128,6,5,0)]),(44,58,88),1,wob=3)
    p.save('plume.webp')
import sys
for f in (sys.argv[1:] or ['toulouse','luxembourg','bank','graph','coffee','feather']): globals()[f]()
