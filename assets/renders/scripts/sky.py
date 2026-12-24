# numpy equirect dusk sky with cloud layers -> sky.exr (via blender) 
import numpy as np, sys
def fbm(n,beta,seed):
    r=np.random.default_rng(seed)
    f=np.fft.fftfreq(n)*n; k=np.hypot(*np.meshgrid(f,f)); k[0,0]=1
    s=np.fft.fft2(r.standard_normal((n,n)))*k**(-beta/2); s[0,0]=0
    a=np.real(np.fft.ifft2(s)); return ((a-a.mean())/a.std()).astype(np.float32)
def samp(t,x,y):
    n=t.shape[0]; x=x%1*n; y=y%1*n
    i=x.astype(int); j=y.astype(int); fx=(x-i); fy=(y-j); i%=n;j%=n; i2=(i+1)%n; j2=(j+1)%n
    return (t[j,i]*(1-fx)+t[j,i2]*fx)*(1-fy)+(t[j2,i]*(1-fx)+t[j2,i2]*fx)*fy
def sm(a,b,x): t=np.clip((x-a)/(b-a),0,1); return t*t*(3-2*t)
def make(sun_az,sun_el,W=6144):
    H=W//2
    # blender equirect: u=0.5 -> -Y? direction handled by az definition: u = (atan2(y,-x)/2pi+.5)
    u=(np.arange(W)+.5)/W; v=(np.arange(H)+.5)/H
    ph=(u-.5)*2*np.pi; el=(v-.5)*np.pi
    P,E=np.meshgrid(ph,el)
    dx=np.cos(E)*np.cos(P); dy=-np.cos(E)*np.sin(P); dz=np.sin(E)
    s=np.array([np.sin(sun_az)*np.cos(sun_el),np.cos(sun_az)*np.cos(sun_el),np.sin(sun_el)])
    c=np.clip(dx*s[0]+dy*s[1]+dz*s[2],-1,1); g=(c+1)/2
    up=np.clip(dz,0,1)[...,None]
    zen=np.array([.018,.055,.15]); mid=np.array([.035,.065,.15]); hor=np.array([.95,.34,.09]); horf=np.array([.085,.085,.17])
    near=(g**40)[...,None]
    H0=horf*(1-near)+hor*near
    t1=np.exp(-up*7); t2=np.exp(-up*2.2)
    col=zen*(1-t2)+mid*(t2-t1*t2)+H0*t1*t2
    ang=np.arccos(c)
    col=col+np.array([1.6,.75,.28])*np.exp(-ang/.085)[...,None]*2.2+np.array([1.0,.30,.08])*np.exp(-ang/.20)[...,None]*.55
    n1=fbm(2048,3.0,3); n2=fbm(2048,2.6,8)
    for h,scale,cov,op,seed in((.075,.034,-.12,.97,.21),(.18,.07,.55,.75,.37)):
        q=1/(np.clip(dz,0,1)+h)
        px=dx*q*scale+seed; py=dy*q*scale*1.25+seed
        def dens(ax,ay): return samp(n1,ax,ay)*.8+samp(n2,ax*3.1,ay*3.1)*.38
        d=dens(px,py); d2=dens(px+s[0]*.012,py+s[1]*.012)
        a=sm(cov-.15,cov+1.0,d)*sm(-.005,.05,dz)*op
        thick=sm(cov,cov+1.9,d)
        lit=np.clip(.5+(d-d2)*2.6,0,1)*(1-.72*thick)
        warm=np.array([2.2,.72,.20])*(g**60)[...,None]*1.3+np.array([.75,.20,.10])*(g**22)[...,None]*.6+np.array([.040,.062,.13])
        dark=np.array([.010,.016,.036])+np.array([.10,.03,.015])*(g**30)[...,None]
        cc=dark*(1-lit[...,None])+warm*lit[...,None]
        edge=np.exp(-ang/.24)*a*(1-a)*4
        cc=cc+np.array([2.6,1.2,.5])*edge[...,None]*.6
        col=col*(1-a[...,None])+cc*a[...,None]
    below=dz<0
    col[below]=np.array([.03,.06,.09])
    return np.dstack([col,np.ones((H,W))]).astype(np.float32)
