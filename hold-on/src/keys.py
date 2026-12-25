"""計算した静止画(キーフレーム)を読み、カメラと物の動きから間のコマを作る。
前後2枚の画素を3次元の位置にもどし、その瞬間の場所へ動かして、手前の面が勝つように張り直す(輪郭がギザギザにならない)。動きは滑らかな曲線でつなぐ"""
from core import *; from core import _bi; import glob
from scipy.spatial.transform import Rotation as Ro
KF=H_+'/kf/'; PD=5; SH=1e5 # PD: 画面の外に足す格子の幅 SH: 自信のない面の目じるし
@njit(**FM)
def _near(z,r,I): # 縁のまわりは、手前の面といっしょに動かす。まわりでいちばん手前の画素の番号
    h,w=z.shape
    for y in prange(h):
        for x in range(w):
            b=z[y,x]*.986; p=y*w+x
            for j in range(max(0,y-r),min(h,y+r+1)):
                for i in range(max(0,x-r),min(w,x+r+1)):
                    if z[j,i]<b: b=z[j,i]; p=j*w+i
            I[y,x]=p
@njit(**FM)
def _rim(z,dn,dp,em,f,S): # 動きのちがう面のさかい目
    h,w=z.shape
    for y in prange(1,h-1):
        for x in range(1,w-1):
            if em[y,x]: continue
            e=0.
            for c in range(3): e=max(e,abs(dn[y,x+1,c]-dn[y,x-1,c]),abs(dn[y+1,x,c]-dn[y-1,x,c]),abs(dp[y,x+1,c]-dp[y,x-1,c]),abs(dp[y+1,x,c]-dp[y-1,x,c]))
            if e*f>2.4*z[y,x]: S[y,x]=1
@njit(**FM)
def _rim2(z,dn,dp,em,f,S): # _rim と同じ。ただし、曲がる指先のように動きがなめらかに変わっていく所(3倍はなれると差も3倍)は、さかい目に数えない
    h,w=z.shape
    for y in prange(3,h-3):
        for x in range(3,w-3):
            if em[y,x]: continue
            for k in range(2):
                a=1-k; b=k; e=0.; g=0.
                for c in range(3):
                    e=max(e,abs(dn[y+b,x+a,c]-dn[y-b,x-a,c]),abs(dp[y+b,x+a,c]-dp[y-b,x-a,c])); g=max(g,abs(dn[y+3*b,x+3*a,c]-dn[y-3*b,x-3*a,c]),abs(dp[y+3*b,x+3*a,c]-dp[y-3*b,x-3*a,c]))
                if e*f>2.4*z[y,x] and g<2.*e and abs(z[y+b,x+a]-z[y-b,x-a])>.0035*z[y,x]: S[y,x]=1 # 奥行きにも段があること(指の途中のしわは、さかい目ではない)
@njit(**FM)
def _hair(zr,z,r,rs,L,J): # ほつれた髪: 奥行きの記録には、手前の点がまばらに残っている(zr: 記録のまま、z: ならしたあと)。その点のまわりは、いちばん近い体(手前の面)といっしょに動かす。J: 体の画素の番号
    h,w=z.shape
    for y in prange(h):
        for x in range(w):
            L[y,x]=0; q=zr[y,x]
            if q<z[y,x]*.75:
                m=1
                for j in range(max(0,y-2),min(h,y+3)):
                    for i in range(max(0,x-2),min(w,x+3)):
                        if z[j,i]<q*1.3: m=0
                L[y,x]=m
    for y in prange(h):
        for x in range(w):
            J[y,x]=-1; a=z[y,x]; n=0; v=0.
            for j in range(max(0,y-r),min(h,y+r+1)):
                for i in range(max(0,x-r),min(w,x+r+1)):
                    if L[j,i] and (j-y)**2+(i-x)**2<=r*r and zr[j,i]<a*.75: n+=1; v+=1./zr[j,i]
            if n==0: continue
            v=n/v; b=rs*rs+1.
            for j in range(max(0,y-rs),min(h,y+rs+1)):
                for i in range(max(0,x-rs),min(w,x+rs+1)):
                    e=(j-y)**2+(i-x)**2
                    if e<b and abs(z[j,i]/v-1.)<.12: b=e; J[y,x]=j*w+i
@njit(**FM)
def _side(z,dn,dp,em,I,R,r,out): # さかい目のまわりの画素が、手前の面(1)か、うしろの面(2)か。まわりでいちばん手前の画素と、いちばん奥の画素の、どちらの動きに近いか
    h,w=z.shape
    for y in prange(h):
        for x in range(w):
            out[y,x]=0
            if not R[y,x]: continue
            a=1e30; b=-1.; ja=np.int64(y); jb=np.int64(y); ia=np.int64(x); ib=np.int64(x)
            for j in range(max(0,y-r),min(h,y+r+1)):
                for i in range(max(0,x-r),min(w,x+r+1)):
                    if em[j,i]: continue
                    if z[j,i]<a: a=z[j,i]; ja=np.int64(j); ia=np.int64(i)
                    if z[j,i]>b: b=z[j,i]; jb=np.int64(j); ib=np.int64(i)
            if b<a*1.003: continue
            n=np.int64(I[y,x]); jj=n//w; ii=n-jj*w; p=0.; q=0.
            for c in range(3): p+=(dn[jj,ii,c]-dn[ja,ia,c])**2+(dp[jj,ii,c]-dp[ja,ia,c])**2; q+=(dn[jj,ii,c]-dn[jb,ib,c])**2+(dp[jj,ii,c]-dp[jb,ib,c])**2
            out[y,x]=1 if p<q else 2
@njit(**FM)
def _split(z,dn,dp,em,f,I,C): # 輪郭では、ぼけやにじみで手前と奥の動きがまざって記録される。まざりぐあいから、どちらの面の画素かを決めて、その面の動きにそろえる
    h,w=z.shape; S=np.zeros((h,w),np.uint8)
    for y in prange(1,h-1):
        for x in range(1,w-1):
            if em[y,x]: continue
            e=0.
            for c in range(3): e=max(e,abs(dn[y,x+1,c]-dn[y,x-1,c]),abs(dn[y+1,x,c]-dn[y-1,x,c]),abs(dp[y,x+1,c]-dp[y,x-1,c]),abs(dp[y+1,x,c]-dp[y-1,x,c]))
            if e*f>2.4*z[y,x]: S[y,x]=1
    for y in prange(h):
        for x in range(w):
            if em[y,x]: continue
            hit=False
            for j in range(max(0,y-4),min(h,y+5)):
                for i in range(max(0,x-4),min(w,x+5)):
                    if S[j,i]: hit=True; break
                if hit: break
            if not hit: continue
            k=f/z[y,x]
            for r in (2,4):
                a0=max(0,y-r); a1=min(h,y+r+1); b0=max(0,x-r); b1=min(w,x+r+1); best=-1.; J1=np.int64(y); K1=np.int64(x)
                for j in range(a0,a1): # いちばん動きのちがう画素
                    for i in range(b0,b1):
                        if em[j,i]: continue
                        q=0.
                        for c in range(3): q+=(dn[j,i,c]-dn[y,x,c])**2+(dp[j,i,c]-dp[y,x,c])**2
                        if q>best: best=q; J1=np.int64(j); K1=np.int64(i)
                best=-1.; J2=np.int64(y); K2=np.int64(x)
                for j in range(a0,a1): # それと正反対の画素
                    for i in range(b0,b1):
                        if em[j,i]: continue
                        q=0.
                        for c in range(3): q+=(dn[j,i,c]-dn[J1,K1,c])**2+(dp[j,i,c]-dp[J1,K1,c])**2
                        if q>best: best=q; J2=np.int64(j); K2=np.int64(i)
                if np.sqrt(best)*k<1.25*4*r: continue # なめらかに曲がっているだけ
                if z[J1,K1]>z[J2,K2]: J1,J2=J2,J1; K1,K2=K2,K1
                a=0.
                for c in range(3): a+=(dn[y,x,c]-dn[J2,K2,c])*(dn[J1,K1,c]-dn[J2,K2,c])+(dp[y,x,c]-dp[J2,K2,c])*(dp[J1,K1,c]-dp[J2,K2,c])
                a/=best
                if a>.5: I[y,x]=J1*w+K1; C[y,x]=1. if a>.9 else .3
                else: I[y,x]=J2*w+K2; C[y,x]=1. if a<.04 else .04
                break
@njit(**FM)
def _move(P,D,V0,V1,E,k,M,f,sh,zo,I,em,X,Y,Z): # 位置 P + k[0]D + k[1]V0 + k[2]V1 + E を、カメラ M から見た場所と奥行きに
    h,w=I.shape; q=PD; o=k[0]!=0 or k[1]!=0 or k[2]!=0; e=E.shape[0]>1; WW=2.*w; HH=2.*h
    for y in prange(h):
        for x in range(w):
            p=I[y,x]; j=p//w; i=p-j*w; a=P[j,i,0]; b=P[j,i,1]; c=P[j,i,2]
            if o: a+=k[0]*D[j,i,0]+k[1]*V0[j,i,0]+k[2]*V1[j,i,0]; b+=k[0]*D[j,i,1]+k[1]*V0[j,i,1]+k[2]*V1[j,i,1]; c+=k[0]*D[j,i,2]+k[1]*V0[j,i,2]+k[2]*V1[j,i,2]
            if e: a+=E[j,i,0]; b+=E[j,i,1]; c+=E[j,i,2]
            cz=max(-(M[2,0]*a+M[2,1]*b+M[2,2]*c+M[2,3]),1e-3); u=(M[0,0]*a+M[0,1]*b+M[0,2]*c+M[0,3])/cz*f+w-sh[0]+(x-i)*2.; v=-(M[1,0]*a+M[1,1]*b+M[1,2]*c+M[1,3])/cz*f+h+sh[1]+(y-j)*2.
            X[y+q,x+q]=((u/WW-.5-zo[1])*zo[0]+.5)*WW; Y[y+q,x+q]=((v/HH-.5-zo[2])*zo[0]+.5)*HH; Z[y+q,x+q]=1e6 if em[y,x] else cz
        for n in range(1,q+1): X[y+q,q-n]=X[y+q,q]-2*n*zo[0]; Y[y+q,q-n]=Y[y+q,q]; Z[y+q,q-n]=Z[y+q,q]; X[y+q,q+w-1+n]=X[y+q,q+w-1]+2*n*zo[0]; Y[y+q,q+w-1+n]=Y[y+q,q+w-1]; Z[y+q,q+w-1+n]=Z[y+q,q+w-1]
    for n in range(1,q+1):
        for x in range(w+2*q): X[q-n,x]=X[q,x]; Y[q-n,x]=Y[q,x]-2*n*zo[0]; Z[q-n,x]=Z[q,x]; X[q+h-1+n,x]=X[q+h-1,x]; Y[q+h-1+n,x]=Y[q+h-1,x]+2*n*zo[0]; Z[q+h-1+n,x]=Z[q+h-1,x]
@njit(**FM)
def _raster(X,Y,Z,Fr,U,V,D,U2,V2,D2,lim,mir): # mir: 引きのばされる所を、うしろの面の模様の折り返しで埋める(砂の地面が、くしの歯のようなすじにならないように)。格子を張り直す。U,V: もとの画の場所(画素)、D: 奥行き(手前が勝つ)。すけた縁(Fr)は別の層(U2,V2,D2)に置き、下の層には「ここは背景」と記す(U=-1e8)
    HH,WW=U.shape; h,w=X.shape; lay=D2.shape[0]>1; nb=72; lo=np.empty(h-1,np.float32); hi=np.empty(h-1,np.float32)
    for j in prange(h-1):
        a=1e9; b=-1e9
        for i in range(w): a=min(a,Y[j,i],Y[j+1,i]); b=max(b,Y[j,i],Y[j+1,i])
        lo[j]=a; hi[j]=b
    for b in prange(nb):
        y0=b*HH//nb; y1=(b+1)*HH//nb
        for y in range(y0,y1):
            for x in range(WW): D[y,x]=1e30; U[y,x]=-1e9; V[y,x]=0.
            if lay:
                for x in range(WW): D2[y,x]=1e30
        for j in range(h-1):
            if hi[j]<y0+.5 or lo[j]>y1-.5: continue
            for i in range(w-1):
                ya=Y[j,i]; yb=Y[j,i+1]; yc=Y[j+1,i]; yd=Y[j+1,i+1]; mn=min(ya,yb,yc,yd); mx=max(ya,yb,yc,yd)
                if mx<y0+.499 or mn>y1-.499: continue
                xa=X[j,i]; xb=X[j,i+1]; xc=X[j+1,i]; xd=X[j+1,i+1]; xn=min(xa,xb,xc,xd); xx=max(xa,xb,xc,xd)
                if xx<.5 or xn>WW-.5: continue
                za=Z[j,i]; zb=Z[j,i+1]; zc=Z[j+1,i]; zd=Z[j+1,i+1]; zn=min(za,zb,zc,zd); zx=max(za,zb,zc,zd)
                fl=0.; uf=vf=-1.; ta=tb=tc=td=0.; sx=sy=0.; big=xx-xn>lim or mx-mn>lim; fr=lay and (Fr[j,i] or Fr[j,i+1] or Fr[j+1,i] or Fr[j+1,i+1])
                if fr and big and (zx>=9e5 or zx>zn*1.012 or xx-xn>9. or mx-mn>9.): continue
                if zn<9e5 and zx>=9e5: # 物の縁と、何もない所のさかい
                    if big: continue
                    za=zb=zc=zd=zn
                elif big and zn<9e5 and (zx>zn*1.012 or xx-xn>9. or mx-mn>9.): # 引きのばされて、奥行きも続いていない所。ほかに何も写っていないときだけ使う
                    fl=SH*2 if xx-xn<64. and mx-mn<64. else SH; kf=0; kn=0; uf=-1.
                    if zx>zn*1.012: # うしろの面の色で埋める(手前の色が、くしの歯のようにのびないように)
                        a=za; b_=za
                        if zb>a: a=zb; kf=1
                        if zc>a: a=zc; kf=2
                        if zd>a: a=zd; kf=3
                        if zb<b_: b_=zb; kn=1
                        if zc<b_: b_=zc; kn=2
                        if zd<b_: b_=zd; kn=3
                        uf=2.*(i-PD)+.5+2*(kf&1)+3*((kf&1)-(kn&1)); vf=2.*(j-PD)+.5+2*(kf>>1)+3*((kf>>1)-(kn>>1))
                        if mir and uf>0:
                            xf=xa if kf==0 else xb if kf==1 else xc if kf==2 else xd; yf=ya if kf==0 else yb if kf==1 else yc if kf==2 else yd; xm=xa if kn==0 else xb if kn==1 else xc if kn==2 else xd; ym=ya if kn==0 else yb if kn==1 else yc if kn==2 else yd; k=1.
                            for _ in range(4): # 折り返した先も、うしろの面であること
                                ok=True; zq=zx
                                for g_ in (.17,.34,.5,.67,.84,1.,1.1):
                                    i_=int((uf+k*g_*(xf-xm)-.5)*.5)+PD; j_=int((vf+k*g_*(yf-ym)-.5)*.5)+PD
                                    if i_<0 or j_<0 or i_>=w or j_>=h or abs(Z[j_,i_]-zq)>.04*zq: ok=False; break
                                    zq=Z[j_,i_]
                                if ok: sx=k*(xf-xm); sy=k*(yf-ym); break
                                k*=.5
                            c_=.5*(zn+zx); ta=0. if za>c_ else 1.; tb=0. if zb>c_ else 1.; tc=0. if zc>c_ else 1.; td=0. if zd>c_ else 1.
                    za=zb=zc=zd=zx*1.002
                if fl==0 and abs(xd-xb-xc+xa)+abs(yd-yb-yc+ya)<.06: # ほとんどの所はそろった四角。まとめて張る
                    ex=xb-xa; ey=yb-ya; gx=xc-xa; gy=yc-ya; ar=ex*gy-gx*ey
                    if abs(ar)<1e-6: continue
                    iv=1/ar; u0=2.*(i-PD)+.5; v0=2.*(j-PD)+.5; ez=zb-za; gz=zc-za
                    for y in range(max(y0,int(np.ceil(mn-.53))),min(y1-1,int(np.floor(mx-.47)))+1):
                        dy=y+.5-ya
                        for x in range(max(0,int(np.ceil(xn-.53))),min(WW-1,int(np.floor(xx-.47)))+1):
                            dx=x+.5-xa; a=(dx*gy-gx*dy)*iv; c=(ex*dy-dx*ey)*iv
                            if a<-.03 or c<-.03 or a>1.03 or c>1.03: continue
                            zz=max(za+a*ez+c*gz,zn)
                            if fr:
                                if zz<D2[y,x]: D2[y,x]=zz; U2[y,x]=u0+2*a; V2[y,x]=v0+2*c
                                if D[y,x]>9.5e5: D[y,x]=9.5e5; U[y,x]=-1e8
                            elif zz<D[y,x]: D[y,x]=zz; U[y,x]=u0+2*a; V[y,x]=v0+2*c
                    continue
                for t in range(2):
                    x0,Y0,z0,u0,v0=xa,ya,za,2.*(i-PD)+.5,2.*(j-PD)+.5
                    if t==0: x1,Y1,z1,u1,v1=xb,yb,zb,u0+2,v0; x2,Y2,z2,u2,v2=xd,yd,zd,u0+2,v0+2
                    else: x1,Y1,z1,u1,v1=xd,yd,zd,u0+2,v0+2; x2,Y2,z2,u2,v2=xc,yc,zc,u0,v0+2
                    if fl>0 and uf>0:
                        q0_,q1_,q2_=(ta,tb,td) if t==0 else (ta,td,tc); u0=uf+q0_*sx; u1=uf+q1_*sx; u2=uf+q2_*sx; v0=vf+q0_*sy; v1=vf+q1_*sy; v2=vf+q2_*sy
                    ar=(x1-x0)*(Y2-Y0)-(x2-x0)*(Y1-Y0)
                    if abs(ar)<1e-7: continue
                    iv=1/ar; p0=max(y0,int(np.ceil(min(Y0,Y1,Y2)-.501))); p1=min(y1-1,int(np.floor(max(Y0,Y1,Y2)-.499))); q0=max(0,int(np.ceil(min(x0,x1,x2)-.501))); q1=min(WW-1,int(np.floor(max(x0,x1,x2)-.499)))
                    for y in range(p0,p1+1):
                        for x in range(q0,q1+1):
                            dx=x+.5-x0; dy=y+.5-Y0; a=(dx*(Y2-Y0)-(x2-x0)*dy)*iv; c=((x1-x0)*dy-dx*(Y1-Y0))*iv
                            if a<-2e-3 or c<-2e-3 or a+c>1.002: continue
                            zz=max(z0+a*(z1-z0)+c*(z2-z0),min(z0,z1,z2))
                            if fr:
                                if zz<D2[y,x]: D2[y,x]=zz; U2[y,x]=u0+a*(u1-u0)+c*(u2-u0); V2[y,x]=v0+a*(v1-v0)+c*(v2-v0)
                                if D[y,x]>9.5e5: D[y,x]=9.5e5; U[y,x]=-1e8
                            elif zz<D[y,x]: D[y,x]=zz; U[y,x]=u0+a*(u1-u0)+c*(u2-u0)+fl; V[y,x]=v0+a*(v1-v0)+c*(v2-v0)
@njit(**FM)
def _share(Ua,Va,Da,Ca,Oa,Ub,Vb,Db,Cb,Ob,e0,e1,far,R,Q,G,VA,VB,VO,DO): # 前後の2枚の重み。R: 前の画の割合、Q: まわりとならしてよいか。奥行きが合わない所は手前を信じる
    h,w=R.shape; ch,cw=Ca.shape; ka=.03*min(max((e0-.7)/.3,0.),1.)**2; kb=.03*min(max((e1-.7)/.3,0.),1.)**2 # はっきり手前の面には、うしろの明るさを、もう1枚の時刻の近くまで混ぜない(黒い人影に空が透けた)
    for y in prange(h):
        for x in range(w):
            wa=wb=0.; da=Da[y,x]; db=Db[y,x]; ua=Ua[y,x]; ub=Ub[y,x]; fa=ua>SH*.5; fb=ub>SH*.5; q=1.
            la=ua>SH*1.5; lb=ub>SH*1.5 # 小さな裂け目
            if fa: ua-=SH*2 if la else SH; Ua[y,x]=ua
            if fb: ub-=SH*2 if lb else SH; Ub[y,x]=ub
            pa=pb=0; ja=min(max(int(Va[y,x]*.5+.25),0),ch-1); ia=min(max(int(ua*.5+.25),0),cw-1); jb=min(max(int(Vb[y,x]*.5+.25),0),ch-1); ib=min(max(int(ub*.5+.25),0),cw-1)
            if da<1e29: # もとの画の端では、もう1枚へなめらかに移る
                wa=e0*min(Ca[ja,ia],1.); pa=Oa[ja,ia]; b=min(ua,2.*cw-ua,Va[y,x],2.*ch-Va[y,x])
                if b<48. and ua>-1e7: wa*=max(b/48.,.003) if b>-2. else 1e-7 # 画の外は、もう1枚の自信のない所(裂け目)よりも、さらに信じない
            if db<1e29:
                wb=e1*min(Cb[jb,ib],1.); pb=Ob[jb,ib]; b=min(ub,2.*cw-ub,Vb[y,x],2.*ch-Vb[y,x])
                if b<48. and ub>-1e7: wb*=max(b/48.,.003) if b>-2. else 1e-7
            if -2e8<ua<-1e7: wa=e0; pa=0
            if -2e8<ub<-1e7: wb=e1; pb=0
            if y&1 and x&1: # 動きのぶれのために、速さと奥行きを半分の大きさで残す
                if wb>wa: VO[y>>1,x>>1,0]=VB[jb,ib,0]; VO[y>>1,x>>1,1]=VB[jb,ib,1]; DO[y>>1,x>>1]=db if db<9e5 else 1e6
                else: VO[y>>1,x>>1,0]=VA[ja,ia,0]; VO[y>>1,x>>1,1]=VA[ja,ia,1]; DO[y>>1,x>>1]=da if da<9e5 else 1e6
                if DO[y>>1,x>>1]>9e5: VO[y>>1,x>>1,0]=0; VO[y>>1,x>>1,1]=0
            if wa>0 and wb>0:
                if da>far and db>far and not fa and not fb: wa/=max(min(Ca[ja,ia],1.),1e-6); wb/=max(min(Cb[jb,ib],1.),1e-6); q=0. # 遠くの地面のはし(尾根)は、時間でなめらかに移る(ギザギザが出た)
                elif fa and not fb:
                    if la and db>9e5: wb*=1e-6 # 裂け目から背景がのぞかないように(裂け目の自信は 1e-4 くらいまで下がる)
                    else: wa*=.003
                elif fb and not fa:
                    if lb and da>9e5: wa*=1e-6
                    else: wb*=.003
                elif not fa:
                    if da>db*1.02: # 手前を信じる。ただし、速く動く縁の自信のない画素(rims)は信じない(とげが出る)
                        if pa and not pb: wb*=.05
                        elif Cb[jb,ib]<1.2 and (Cb[jb,ib]>.012 or Ca[ja,ia]<.012): wa*=ka*min(Cb[jb,ib],1.) if Cb[jb,ib]>.5 or (pb and da>15000.) else .03 # ほつれた髪(1.5)は、時間でなめらかに移る
                        q=0.
                    elif db>da*1.02:
                        if pb and not pa: wa*=.05
                        elif Ca[ja,ia]<1.2 and (Ca[ja,ia]>.012 or Cb[jb,ib]<.012): wb*=kb*min(Ca[ja,ia],1.) if Ca[ja,ia]>.5 or (pa and db>15000.) else .03 # 体の内側(すけていない所)と空なら、自信が低くても体
                        q=0.
                    elif pa and not pb: wb*=.05
                    elif pb and not pa: wa*=.05
            else: q=0.
            s=wa+wb; r=wa/s if s>0 else -1.; R[y,x]=r; Q[y,x]=q; G[y,x]=r*q
@njit(**FM)
def _ratio(A,B,Ua,Va,Ub,Vb,Da,Db,Q,R,e0,SA,SB): # 本当に両方に写っている所(引きのばされた面は除く)で、前後の画の明るさの比を 16画素の区画ごとに測る
    h,w=Q.shape; hh,ww=A.shape[:2]; th,tw=SA.shape[:2]
    for ty in prange(th):
        for y in range(ty*16+1,min(h,ty*16+16),3):
            for x in range(1,w,3):
                if Q[y,x]<=0 or abs(R[y,x]-e0)>.03 or Da[y,x]>9e5 or Db[y,x]>9e5: continue
                i=min(max(int(Ua[y,x]),0),ww-1); j=min(max(int(Va[y,x]),0),hh-1); k=min(max(int(Ub[y,x]),0),ww-1); l=min(max(int(Vb[y,x]),0),hh-1); tx=x>>4
                for c in range(3): SA[ty,tx,c]+=min(A[j,i,c],8.); SB[ty,tx,c]+=min(B[l,k,c],8.)
@njit(**FM)
def _relight(o,K,R,Q,G,e0,e1): # 片方の画だけで埋めた所の明るさを、まわりにそろえる
    h,w=R.shape; th,tw=K.shape[:2]
    for y in prange(h):
        fy=min(max((y+.5)/16-.5,0.),th-1.001); j=int(fy); v=fy-j
        for x in range(w):
            g=R[y,x]
            if g<0: continue
            if Q[y,x]>0: g=G[y,x]
            if abs(g-e0)<.015: continue
            fx=min(max((x+.5)/16-.5,0.),tw-1.001); i=int(fx); u=fx-i
            for c in range(3): r=(K[j,i,c]*(1-u)+K[j,i+1,c]*u)*(1-v)+(K[j+1,i,c]*(1-u)+K[j+1,i+1,c]*u)*v; o[y,x,c]*=(e0+e1*r)/(g+(1-g)*r)
def relight(o,A,B,m0,m1,R,Q,G,e0,e1,fine=0,wf=0.): # fine: 1未満の幅(区画)。輪郭のすぐそばの影まで合わせる(割合 wf)
    if min(e0,e1)<.01: return
    n=(-(-H//16),-(-W//16),3); SA,SB=np.zeros(n,np.float32),np.zeros(n,np.float32); _ratio(A,B,*m0[:2],*m1[:2],m0[2],m1[2],Q,R,e0,SA,SB); q=lambda S: (wf*cv2.GaussianBlur(S,(0,0),fine) if fine and wf>0 else 0.)+(1-.88*wf)*(cv2.GaussianBlur(S,(0,0),1.6)+.02*cv2.GaussianBlur(S,(0,0),7.)); k=np.clip((q(SB)+.02)/(q(SA)+.02),.35,2.8).astype(np.float32); _relight(o,k,R,Q,G,e0,e1)
def _mk(N): # N: 色の数(3 か 4)。数を決めうちにすると速い
    @njit(**FM)
    def _mix(A,B,Ua,Va,Ub,Vb,R,Q,G,out,ho):
        h,w=out.shape[:2]; hh,ww=A.shape[:2]; f=np.float32; h_=f(.5); f2,f3,f4,f5=f(2),f(3),f(4),f(5); l_,u_=f(.98),f(1.02)
        for y in prange(h):
            n=0
            for x in range(w):
                wa=R[y,x]
                if wa<0:
                    n+=1; out[y,x,0]=-1
                    for c in range(1,N): out[y,x,c]=0
                    continue
                if Q[y,x]>0: wa=G[y,x]
                if wa>f(.996): wa=f(1)
                elif wa<f(.004): wa=f(0)
                for c in range(N): out[y,x,c]=0
                for k in range(2):
                    if k==0: I=A; wt=wa; px=Ua[y,x]; py=Va[y,x]
                    else: I=B; wt=f(1)-wa; px=Ub[y,x]; py=Vb[y,x]
                    if wt<=0 or px<f(-1e7): continue
                    px=min(max(px,f(1)),f(ww-2.001)); py=min(max(py,f(1)),f(hh-2.001)); i=int(px); j=int(py); u=px-f(i); v=py-f(j); u2=u*u; u3=u2*u; v2=v*v; v3=v2*v; a0=h_*(f2*u2-u-u3); a1=h_*(f2-f5*u2+f3*u3); a2=h_*(u+f4*u2-f3*u3); a3=h_*(u3-u2); b0=h_*(f2*v2-v-v3); b1=h_*(f2-f5*v2+f3*v3); b2=h_*(v+f4*v2-f3*v3); b3=h_*(v3-v2)
                    for c in range(N):
                        p0=I[j,i,c]; p1=I[j,i+1,c]; p2=I[j+1,i,c]; p3=I[j+1,i+1,c]
                        q=b0*(a0*I[j-1,i-1,c]+a1*I[j-1,i,c]+a2*I[j-1,i+1,c]+a3*I[j-1,i+2,c])+b1*(a0*I[j,i-1,c]+a1*p0+a2*p1+a3*I[j,i+2,c])+b2*(a0*I[j+1,i-1,c]+a1*p2+a2*p3+a3*I[j+1,i+2,c])+b3*(a0*I[j+2,i-1,c]+a1*I[j+2,i,c]+a2*I[j+2,i+1,c]+a3*I[j+2,i+2,c])
                        out[y,x,c]+=wt*min(max(q,min(min(p0,p1),min(p2,p3))*l_),max(max(p0,p1),max(p2,p3))*u_)
            ho[y]=n
    return _mix
_mix3,_mix4=_mk(3),_mk(4)
@njit(**FM)
def _fringe(o,A,B,Da,Ua2,Va2,Da2,Db,Ub2,Vb2,Db2,R,e0,e1,VA,VB,VO,DO,NK,lo,hi): # すけた縁(産毛・髪・輪郭)を、うしろの面の上に重ねる
    h,w=R.shape; hh,ww=A.shape[:2]; f=np.float32; h_=f(.5); f2,f3,f4,f5=f(2),f(3),f(4),f(5); l_,u_=f(.98),f(1.02); s_=1/(e0+e1); e0=f(e0*s_); e1=f(e1*s_); ch,cw=VA.shape[:2]
    for y in prange(h):
        F=np.empty(4,np.float32)
        for x in range(w):
            da=Da2[y,x]; db=Db2[y,x]; d1=Da[y,x]; d2=Db[y,x]; dd=d1 if R[y,x]>.5 else d2; ka=da<1e29 and da<d1*1.004 and (da<dd*1.012 or dd>9e5) and e0>f(.004); kb=db<1e29 and db<d2*1.004 and (db<dd*1.012 or dd>9e5) and e1>f(.004)
            ka=ka and lo<=da<hi; kb=kb and lo<=db<hi # lo,hi: この奥行きの縁だけを重ねる
            if not (ka or kb): continue
            F[0]=F[1]=F[2]=F[3]=0; full=NK.shape[0]>1 and ((ka and not kb and NK[y,x]&2) or (kb and not ka and NK[y,x]&1)) # もう1枚に写っていない所(人のかげ・画の外)では、写っているほうだけで縁を作る(地平線のぼけが、段になって欠けた)
            for k in range(2):
                if k==0:
                    if not ka: continue
                    I=A; wt=f(1) if full else e0; px=Ua2[y,x]; py=Va2[y,x]
                else:
                    if not kb: continue
                    I=B; wt=f(1) if full else e1; px=Ub2[y,x]; py=Vb2[y,x]
                px=min(max(px,f(1)),f(ww-2.001)); py=min(max(py,f(1)),f(hh-2.001)); i=int(px); j=int(py); u=px-f(i); v=py-f(j); u2=u*u; u3=u2*u; v2=v*v; v3=v2*v; a0=h_*(f2*u2-u-u3); a1=h_*(f2-f5*u2+f3*u3); a2=h_*(u+f4*u2-f3*u3); a3=h_*(u3-u2); b0=h_*(f2*v2-v-v3); b1=h_*(f2-f5*v2+f3*v3); b2=h_*(v+f4*v2-f3*v3); b3=h_*(v3-v2)
                for c in range(4):
                    p0=I[j,i,c]; p1=I[j,i+1,c]; p2=I[j+1,i,c]; p3=I[j+1,i+1,c]
                    q=b0*(a0*I[j-1,i-1,c]+a1*I[j-1,i,c]+a2*I[j-1,i+1,c]+a3*I[j-1,i+2,c])+b1*(a0*I[j,i-1,c]+a1*p0+a2*p1+a3*I[j,i+2,c])+b2*(a0*I[j+1,i-1,c]+a1*p2+a2*p3+a3*I[j+1,i+2,c])+b3*(a0*I[j+2,i-1,c]+a1*I[j+2,i,c]+a2*I[j+2,i+1,c]+a3*I[j+2,i+2,c])
                    F[c]+=wt*min(max(q,min(min(p0,p1),min(p2,p3))*l_),max(max(p0,p1),max(p2,p3))*u_)
            a=f(1)-min(max(F[3],f(0)),f(1))
            for c in range(4): o[y,x,c]=F[c]+a*max(o[y,x,c],f(0))
            if y&1 and x&1 and F[3]>.15:
                if ka and (e0>=e1 or not kb): j=min(max(int(Va2[y,x]*.5+.25),0),ch-1); i=min(max(int(Ua2[y,x]*.5+.25),0),cw-1); VO[y>>1,x>>1,0]=VA[j,i,0]; VO[y>>1,x>>1,1]=VA[j,i,1]; DO[y>>1,x>>1]=da
                else: j=min(max(int(Vb2[y,x]*.5+.25),0),ch-1); i=min(max(int(Ub2[y,x]*.5+.25),0),cw-1); VO[y>>1,x>>1,0]=VB[j,i,0]; VO[y>>1,x>>1,1]=VB[j,i,1]; DO[y>>1,x>>1]=db
@njit(**FM)
def _fill(o,ho,of,V): # どちらにも写っていない小さなすき間を、まわりの色で埋める
    h,w,nc=o.shape
    for y in prange(h):
        if ho[y]==0: continue
        k=of[y]
        for x in range(w):
            if o[y,x,0]>-.5: continue
            for c in range(nc): V[k,c]=0
            r=1; n=0
            while n==0 and r<240:
                st=r//3+1
                for d in range(-r,r+1,st):
                    for (i,j) in ((x+d,y-r),(x-d,y+r),(x-r,y-d),(x+r,y+d)):
                        if 0<=i<w and 0<=j<h and o[j,i,0]>-.5:
                            n+=1
                            for c in range(nc): V[k,c]+=o[j,i,c]
                r+=st
            for c in range(nc): V[k,c]/=max(n,1)
            k+=1
    for y in prange(h):
        if ho[y]==0: continue
        k=of[y]
        for x in range(w):
            if o[y,x,0]>-.5: continue
            for c in range(nc): o[y,x,c]=V[k,c]
            k+=1
def fill(o,ho): of=np.r_[0,np.cumsum(ho)]; _fill(o,ho,of,np.empty((max(1,of[-1]),o.shape[2]),np.float32)); return o
@njit(**FM)
def _ground(o,K,D,of,V): # 前後どちらの静止画でも隠れている地面(K)を、まわりの同じ奥行きの地面の色でなめらかに埋める。引きのばすと、人の縁の明るい毛の色が、すじになってのびた
    h,w,nc=o.shape
    for y in prange(h):
        k=of[y]
        if of[y+1]==k: continue
        S=np.empty((32,nc),np.float32); Wt=np.empty(32,np.float32); L=np.empty(32,np.float32)
        for x in range(w):
            if K[y,x]==0: continue
            z=D[y,x]; n=0
            for a in range(32):
                ca=np.cos(a*np.pi/16+.05); sa=np.sin(a*np.pi/16+.05); r=1.; run=0
                while r<200.:
                    i=int(x+.5+ca*r); j=int(y+.5+sa*r)
                    if i<0 or j<0 or i>=w or j>=h: break
                    run=run+1 if K[j,i]==0 and abs(D[j,i]/z-1.)<.06 else 0
                    if run>=5:
                        L[n]=0.
                        for c in range(nc): S[n,c]=o[j,i,c]; L[n]+=o[j,i,c]
                        Wt[n]=1./(r+6.)**2; n+=1; break
                    r+=1.+r*.05
            for c in range(nc): V[k,c]=o[y,x,c]
            if n>2:
                q=np.argsort(L[:n]); t=Wt[:n].sum(); u=0.; g=0.
                for c in range(nc): V[k,c]=0.
                for m in q: # 明るすぎる色(毛の縁)と暗すぎる色(人)は使わない
                    b=max(min(u+Wt[m],.70*t)-max(u,.15*t),0.); u+=Wt[m]; g+=b
                    for c in range(nc): V[k,c]+=b*S[m,c]
                for c in range(nc): V[k,c]/=g
            k+=1
    for y in prange(h):
        k=of[y]
        if of[y+1]==k: continue
        for x in range(w):
            if K[y,x]:
                for c in range(nc): o[y,x,c]=V[k,c]
                k+=1
@njit(**FM)
def _rows(o,C,V): # 人のかげで、どちらの静止画にも写っていない遠くの地面と地平線(C=2)を、同じ行の、写っている遠く(C=1)の色でつなぐ
    h,w,nc=o.shape
    for y in prange(h):
        n=0; e=np.zeros((400,2),np.int64); x=0
        while x<w and n<400: # 写っている遠くの、続いている所
            if C[y,x]!=1: x+=1; continue
            a=x
            while x<w and C[y,x]==1: x+=1
            if x-a>=12: e[n,0]=a; e[n,1]=x; n+=1
        if n==0: continue
        cl=np.zeros(nc,np.float32); cr=np.zeros(nc,np.float32); x=0; k=0
        while x<w:
            if C[y,x]!=2: x+=1; continue
            a=x
            while x<w and C[y,x]==2: x+=1
            while k<n and e[k,1]<=a: k+=1
            L=k-1; Rr=k if k<n else -1 # 左と右の、いちばん近い所
            for c in range(nc): cl[c]=0; cr[c]=0
            if L>=0:
                j1=e[L,1]-2; j0=max(e[L,0],j1-24)
                for c in range(nc):
                    for j in range(j0,j1): cl[c]+=o[y,j,c]
                    cl[c]/=j1-j0
            if Rr>=0:
                j0=e[Rr,0]+2; j1=min(e[Rr,1],j0+24)
                for c in range(nc):
                    for j in range(j0,j1): cr[c]+=o[y,j,c]
                    cr[c]/=j1-j0
            for i in range(a,x):
                p=1./(i-e[L,1]+12.)**2 if L>=0 else 0.; q=1./(e[Rr,0]-i+12.)**2 if Rr>=0 else 0.; t=1./(p+q)
                for c in range(nc): o[y,i,c]=(p*cl[c]+q*cr[c])*t
                V[y,i]=1
@njit(**FM)
def _state(U,V,D,D2,zn,S): # 1枚の静止画から見た、その画素: 0 何もない 1 手前 2 遠くの地面 3 空 4 遠くの縁(地平線のぼけ) 5 手前の毛のうしろ 6 引きのばした所 7 小さな裂け目 8 画の外
    h,w=D.shape
    for y in prange(h):
        a=0; b=w-1
        while a<w and D[y,a]>1e29: a+=1
        while b>=0 and D[y,b]>1e29: b-=1
        for x in range(w):
            u=U[y,x]; d=D[y,x]
            if x<a or x>b: S[y,x]=8
            elif d>1e29: S[y,x]=0
            elif u>SH*.5: S[y,x]=1 if d<zn else 7 if u>SH*1.5 else 6
            elif u<-1e7: S[y,x]=5 if D2[y,x]<zn else 4 if D2[y,x]<1e29 else 3
            elif u<2 or u>w-2 or V[y,x]<2 or V[y,x]>h-2: S[y,x]=8
            else: S[y,x]=1 if d<zn else 2 if d<9e5 else 5 if D2[y,x]<zn else 3
@njit(**FM)
def _top(S,T): # 1枚の静止画の中で、空のすぐ下に遠くの地面(か、そのぼけた縁)がある行。その静止画だけで見た、本当の地平線
    h,w=S.shape
    for x in prange(w):
        T[x]=1e9
        for y in range(0,h-9):
            if S[y,x]==3 and (S[y+1,x]==4 or S[y+1,x]==2):
                k=0
                for j in range(y+1,y+9):
                    if S[j,x]==2 or S[j,x]==4 or S[j,x]==7: k+=1
                if k==8: T[x]=y+1; break
def skyline(S): # 列ごとの地平線の行。見えない列は、左右の見えている列からつなぐ
    w=S.shape[1]; t=np.empty(w); _top(S,t); x=np.nonzero(t<1e8)[0]
    if len(x)<80: return np.full(w,1e9)
    y=t[x]; k=np.ones(len(x),bool)
    for e in (60.,30.,24.):
        c=np.polyfit(x[k]/w,y[k],1); k=np.abs(np.polyval(c,x/w)-y)<e
        if k.sum()<80: return np.full(w,1e9)
    return np.interp(np.arange(w),x[k],y[k])+4.
@njit(**FM)
def _unsky(S,D,HL): # 自分の地平線より下に見えている空は、人のかげで地面が抜けた所。「何もない」にもどす
    h,w=D.shape
    for y in prange(h):
        for x in range(w):
            if S[y,x]==3 and y>HL[x]: S[y,x]=0; D[y,x]=1e30
@njit(**FM)
def _class(A,B,R,D,zn,C):
    h,w=D.shape
    for y in prange(h):
        for x in range(w):
            a=A[y,x]; b=B[y,x]; d=D[y,x]
            if d<zn: C[y,x]=0
            elif (a==2 and (R[y,x]>=.5 or b!=2)) or b==2 or a==4 or b==4: C[y,x]=1
            elif (a==3 and (b==3 or b==8)) or (b==3 and a==8): C[y,x]=1
            elif (a==7 or b==7) and d<9e5: C[y,x]=3
            else: C[y,x]=2
def rows(o,A,B,R,D,zn):
    C=np.empty(D.shape,np.uint8); _class(A,B,R,D,zn,C); n=cv2.resize((C==0).astype(np.uint8),(W//4,H//4),interpolation=cv2.INTER_NEAREST); q=np.ones((13,13),np.uint8); n=cv2.resize(cv2.erode(cv2.dilate(n,q),q),(W,H),interpolation=cv2.INTER_NEAREST); C[(C==2)&(n>0)&(D>1e29)]=0 # 体の中の細いすき間は、体の色のまま
    C[(cv2.dilate((C==2).astype(np.uint8),np.ones((3,11),np.uint8))>0)&(C==1)]=2; V=np.zeros(C.shape,np.uint8); g=o.copy(); _rows(g,C,V)
    if V.any(): # 地面の行ごとの色のちがいが、人のわきに横線になって出るのをならす
        yy=np.nonzero(V.any(1))[0]; xx=np.nonzero(V.any(0))[0]; q=np.s_[yy[0]:yy[-1]+1,xx[0]:xx[-1]+1]; k=((V[q]>0)&(g[q][...,3]>.98)).astype(np.float32); K=k[...,None]>0; b=np.ones((15,1),np.uint8)
        t=cv2.erode(np.where(K,cv2.dilate(np.where(K,g[q],np.float32(-1e9)),b),np.float32(1e9)),b); g[q]=np.where(K,cv2.GaussianBlur(np.where(K,t,np.float32(0)),(1,41),0,sigmaY=8.)/np.maximum(cv2.GaussianBlur(k,(1,41),0,sigmaY=8.),1e-4)[...,None],g[q])
    if V.any(): k=V.astype(np.float32); m=np.maximum(cv2.GaussianBlur(k,(1,9),0,sigmaY=1.6),1e-4); g=cv2.GaussianBlur(g*k[...,None],(1,9),0,sigmaY=1.6)/m[...,None]; e=np.clip((np.maximum(np.abs(g[...,3]-o[...,3]),np.abs(g[...,1]-o[...,1])/(np.maximum(o[...,1],g[...,1])+.02))-.05)/.10,0,1)*k; o+=(g-o)*cv2.GaussianBlur(e,(0,0),1.2)[...,None]*k[...,None]
def on_plane(K,D,St,Ds,zn): # 隠れている所のうち、平らな地面の上だけを残す(人の体の色を地面でぬらないように)。地面の面は、写っている遠くの地面から決める
    P=[]; Z=[]
    for S,d in zip(St,Ds): q=S[::8,::8]==2; y,x=np.nonzero(q); P.append(np.stack([np.ones(len(x)),x*8/W,y*8/H],1)); Z.append(1/d[::8,::8][q].astype(np.float64))
    P=np.concatenate(P); Z=np.concatenate(Z); K=K.copy()
    if len(Z)<200: K[:]=0; return K
    c=np.linalg.lstsq(P,Z,rcond=None)[0]; k=np.abs(P@c-Z)<.01; c=np.linalg.lstsq(P[k],Z[k],rcond=None)[0] if k.sum()>200 else c
    f=(c[0]+c[1]*np.arange(W)/W)[None].astype(np.float32)+(c[2]*np.arange(H)/H)[:,None].astype(np.float32); p=((K>0)&(np.abs(D*f-1)<=.06)&(D<=zn)).astype(np.uint8); K=cv2.morphologyEx(p,cv2.MORPH_CLOSE,np.ones((31,1),np.uint8))&(K>0).astype(np.uint8); D[(K>0)&(p==0)]=(1/np.maximum(f,1e-3))[(K>0)&(p==0)] # 上下が地面なら、奥行きがまちがっている数行も地面
    if 'PLN' in os.environ: print('面',np.round(c,3),'残り',float(np.abs(P@c-Z).mean()),int(np.count_nonzero(K)))
    return K
def filled(m): # 裂け目を、となりの面の点でうめた所(指している場所が、ちょうど画素のまん中になる)
    U,V,D=m; h=lambda A: np.abs(A-np.floor(A)-.5)<1e-3; k=(h(U)&h(V)&(D<9e5)).astype(np.uint8); return cv2.morphologyEx(k,cv2.MORPH_CLOSE,cv2.getStructuringElement(cv2.MORPH_ELLIPSE,(7,7)))&(D<9e5).astype(np.uint8)
def far_state(m0,m1,m2,zn):
    r=[]
    for m,q in zip((m0,m1),m2): S=np.empty((H,W),np.uint8); _state(*m,q[2],zn,S); _unsky(S,m[2],skyline(S)); r.append(S)
    return r
def ground(o,K,D):
    n=np.count_nonzero(K,axis=1); of=np.r_[0,np.cumsum(n)]
    if of[-1]==0: return
    _ground(o,K,D,of,np.empty((of[-1],o.shape[2]),np.float32)); y=np.nonzero(n)[0]; c=np.nonzero(K.any(0))[0]; q=np.s_[max(y[0]-12,0):y[-1]+13,max(c[0]-12,0):c[-1]+13]; k=(K[q]>0).astype(np.float32); m=cv2.GaussianBlur(k,(0,0),3.)[...,None]; o[q]=np.where(k[...,None]>0,cv2.GaussianBlur(o[q]*k[...,None],(0,0),3.)/np.maximum(m,1e-4),o[q])
@njit(**FM)
def _fetch(P,D,M,f,sh,zb,F,out): # 動いた先の点の速さを、となりの静止画から読む。見えていなければ平均の速さ
    h,w=zb.shape
    for y in prange(h):
        for x in range(w):
            a=P[y,x,0]+D[y,x,0]; b=P[y,x,1]+D[y,x,1]; c=P[y,x,2]+D[y,x,2]; z=-(M[2,0]*a+M[2,1]*b+M[2,2]*c+M[2,3]); ok=z>1e-3
            if ok: i=int(((M[0,0]*a+M[0,1]*b+M[0,2]*c+M[0,3])/z*f+w-sh[0])*.5); j=int((-(M[1,0]*a+M[1,1]*b+M[1,2]*c+M[1,3])/z*f+h+sh[1])*.5); ok=0<=i<w and 0<=j<h and abs(zb[j,i]-z)<z*.02
            for k in range(3): out[y,x,k]=F[j,i,k] if ok else D[y,x,k]
@njit(**FM)
def _seam1(Ua,Va,Ub,Vb,R,E,ho): # 面の切れ目(もとの画の場所が飛ぶ所)をさがす
    h,w=R.shape
    for y in prange(h):
        n=0
        for x in range(w):
            e=0
            if 1<y<h-2 and 1<x<w-2 and R[y,x]>=0:
                if R[y,x]>.5: U=Ua; V=Va
                else: U=Ub; V=Vb
                u=U[y,x]; v=V[y,x]
                if abs(U[y,x+1]-u-1)+abs(V[y,x+1]-v)>3 or abs(u-U[y,x-1]-1)+abs(V[y,x-1]-v)>3 or abs(V[y+1,x]-v-1)+abs(U[y+1,x]-u)>3 or abs(v-V[y-1,x]-1)+abs(U[y-1,x]-u)>3: e=1
            E[y,x]=e; n+=e
        ho[y]=n
@njit(**FM)
def _seam2(o,E,ho,of,V): # 切れ目の画素だけ、まわりとなじませる
    h,w,nc=o.shape
    for y in prange(h):
        if ho[y]==0: continue
        k=of[y]
        for x in range(w):
            if not E[y,x]: continue
            for c in range(nc): V[k,c]=0
            t=0.
            for j in range(-2,3):
                for i in range(-2,3):
                    g=np.exp(-(i*i+j*j)/2.9); t+=g
                    for c in range(nc): V[k,c]+=o[y+j,x+i,c]*g
            for c in range(nc): V[k,c]/=t
            k+=1
    for y in prange(h):
        if ho[y]==0: continue
        k=of[y]
        for x in range(w):
            if E[y,x]:
                for c in range(nc): o[y,x,c]=V[k,c]
                k+=1
@njit(**FM)
def _tiles(V,T): # 32画素の区画ごとの、いちばん大きな動き(まわりの区画もふくむ)
    h,w=T.shape[:2]; A=np.zeros((h,w,2),np.float32); hh,ww=V.shape[:2]
    for y in prange(h):
        for x in range(w):
            b=0.
            for j in range(y*16,min(hh,y*16+16)):
                for i in range(x*16,min(ww,x*16+16)):
                    q=V[j,i,0]**2+V[j,i,1]**2
                    if q>b: b=q; A[y,x,0]=V[j,i,0]; A[y,x,1]=V[j,i,1]
    for y in prange(h):
        for x in range(w):
            b=-1.
            for j in range(max(0,y-1),min(h,y+2)):
                for i in range(max(0,x-1),min(w,x+2)):
                    q=A[j,i,0]**2+A[j,i,1]**2
                    if q>b: b=q; T[y,x,0]=A[j,i,0]; T[y,x,1]=A[j,i,1]
@njit(**FM)
def _blur(o,V,D,T,out): # 半開きのシャッター(180度)ぶん、動いた向きに流す。手前と奥を分けて重ねる
    h,w,nc=o.shape; th,tw=T.shape[:2]; mv=60.
    for y in prange(h):
        S=np.empty(nc)
        for x in range(w):
            r=np.sin(x*12.9898+y*78.233)*43758.5453; r-=np.floor(r); r2=np.sin(x*39.346+y*11.135)*24634.6345; r2-=np.floor(r2)
            ty=min(max(int((y+(r-.5)*24)/32),0),th-1); tx=min(max(int((x+(r2-.5)*24)/32),0),tw-1); a=T[ty,tx,0]; b=T[ty,tx,1]; m=np.sqrt(a*a+b*b)
            if m<1.3:
                for c in range(nc): out[y,x,c]=o[y,x,c]
                continue
            if m>mv: a*=mv/m; b*=mv/m; m=mv
            j0=y>>1; i0=x>>1; vp=max(min(np.sqrt(V[j0,i0,0]**2+V[j0,i0,1]**2),mv),1.)*.5; zp=D[j0,i0]; n=min(max(int(m*.45),5),19)|1; ws=1/(2*vp)*(1./1.)*1.; 
            for c in range(nc): S[c]=o[y,x,c]*ws
            for k in range(n):
                if k==n//2: continue
                q=(k+.5+(r-.5)*.95)/n-.5; xx=x+a*q; yy=y+b*q; i=int(xx+.5); j=int(yy+.5)
                if i<0 or j<0 or i>=w or j>=h: continue
                d=m*abs(q); jq=j>>1; iq=i>>1; vq=max(min(np.sqrt(V[jq,iq,0]**2+V[jq,iq,1]**2),mv),1.)*.5; zq=D[jq,iq]; e=.012*min(zp,zq); f=min(max(1-(zq-zp)/e,0.),1.); g=min(max(1-(zp-zq)/e,0.),1.) # f: q が手前 g: p が手前
                u=f*(1. if d<=vq else max(0.,1-(d-vq)))/(2*vq)+g*(1. if d<=vp else max(0.,1-(d-vp)))/(2*vp); u*=m/n; ws+=u
                for c in range(nc): S[c]+=o[j,i,c]*u
            for c in range(nc): out[y,x,c]=S[c]/ws
def settle(z,dn,dp): # ピントの外れた輪郭では、奥行きが画素ごとにばらつく。なめらかな輪郭にそろえ、動きもその面のものにする
    q=np.ascontiguousarray(z,np.float32)
    for _ in range(6): q=cv2.medianBlur(q,5)
    bad=np.abs(z/q-1)>.012; D=np.dstack([dn,dp]).astype(np.float32); M=np.dstack([cv2.medianBlur(cv2.medianBlur(np.ascontiguousarray(D[...,c]),5),5) for c in range(6)]); D[bad]=M[bad]; return np.where(bad,q,z).astype(np.float32),np.ascontiguousarray(D[...,:3]),np.ascontiguousarray(D[...,3:])
@njit(**FM)
def _crest(z,op,far,n,up): # 遠くの地面のはし(尾根): 浅い角度の奥行きの乱れで、はしがギザギザになる。はしの下 n 行と、その上の何もない所を、少し手前の奥行きの「壁」にそろえて、画のはしの線ごと動かす
    h,w=z.shape; cy=np.full(w,-1); cz=np.full(w,-1.); c=0
    for x in range(w):
        for y in range(1,h-n-1):
            if op[y,x] and far<z[y,x]<15000. and not op[y-1,x]:
                cy[x]=y; k=1
                for j in range(y,y+n+1):
                    if not op[j,x] or z[j,x]<far*.5 or z[j,x]>z[y,x]*1.3: k=0
                if k: cz[x]=z[y+n,x]
                break
    for x in range(w):
        if cy[x]<0: continue
        q=np.array([cz[i] for i in range(max(0,x-60),min(w,x+61),2) if cz[i]>0 and abs(cy[i]-cy[x])<16])
        if len(q)<4: continue
        m=np.median(q); y=cy[x]
        for j in range(y,min(h,y+n+1)):
            if op[j,x] and far*.5<z[j,x]<15000.: z[j,x]=min(z[j,x],m); c+=1
        for j in range(y-1,max(-1,y-up),-1):
            if op[j,x] or z[j,x]>15000.: break
            if z[j,x]>far*.5: z[j,x]=min(z[j,x],m)
    return c
class Key:
    def __init__(s,path,back=330.,margin=48,sheet=0,soft=0,cut=0,hair=0,far=0,roll=0): # roll: 曲がる指先を、さかい目と取りちがえない(_rim2)。隠れた点の速さも、となりにそろえる(_fetch2, spread)。 far: これより遠い地面のはしを、まっすぐなまま動かす(_crest)。 hair: 地面を背にした、ほつれた髪を、体といっしょに動かす(ほつれのまわりの幅、半分の画の画素) cut: 切り抜きの画の rim。0 使わない 1 縁の動きだけ直す(手の場面では輪郭がかえって乱れた) soft: ピントの外れた輪郭のにじみの幅(半分の画の画素)。にじみごと手前の面と動かす
        # back: 何もない所の奥行き(cm) sheet: 毛並みのように細かいものを、なめらかな1枚の布として動かす(ならす幅、半分の画の画素)
        s.cut=cut; s.roll=roll; d=np.load(path); c=d['cam']; im=d['rgb'].astype(np.float32); q=W/c[17]; s.M=c[:16].reshape(4,4); s.f=c[16]*q; s.sx,s.sy=c[19]*q,c[20]*q; s.im=im if im.shape[1]==W else np.maximum(cv2.resize(im,(W,H),interpolation=cv2.INTER_CUBIC),0)
        R=lambda a,i=cv2.INTER_NEAREST: a if a.shape[1]==W//2 else cv2.resize(a,(W//2,H//2),interpolation=i)
        z=d['z'].copy(); dn=d['dn'].astype(np.float32); dp=d['dp'].astype(np.float32)
        if 'a' in d.files: g=d['a'][::2,::2].astype(np.float32)/255; z[g<.2]=1e9; g=1/np.maximum(g,.2)[...,None]; dn*=g; dp*=g # 縁の画素の動きは、おおっている割合だけ小さく記録されているので、もどす
        z=R(z).copy(); no=~(z<1e6); z[no]=back; dn=R(dn); dp=R(dp); s.em=np.zeros((H//2,W//2),np.uint8)
        if 'a' in d.files:
            a=d['a'].astype(np.float32)/255; a=a if a.shape[1]==W else np.clip(cv2.resize(a,(W,H),interpolation=cv2.INTER_CUBIC),0,1); s.im=np.dstack([s.im,a]); ds,lb=cv2.distanceTransformWithLabels(no.astype(np.uint8),cv2.DIST_L2,5,labelType=cv2.DIST_LABEL_PIXEL); iy,ix=np.nonzero(~no); L=np.zeros(lb.max()+1,np.int64); L[lb[iy,ix]]=np.arange(len(iy)); k=no&(ds<margin); j=L[lb[k]]; z[k]=z[iy[j],ix[j]]; dn=dn.copy(); dp=dp.copy(); dn[k]=dn[iy[j],ix[j]]; dp[k]=dp[iy[j],ix[j]]; w=(~no|k).astype(np.float32); wb=np.maximum(cv2.GaussianBlur(w,(0,0),2.2),1e-3); z[k]=(cv2.GaussianBlur(np.where(w>0,z,0).astype(np.float32),(0,0),2.2)/wb)[k]; dn[k]=(cv2.GaussianBlur(dn*w[...,None],(0,0),2.2)/wb[...,None])[k]; dp[k]=(cv2.GaussianBlur(dp*w[...,None],(0,0),2.2)/wb[...,None])[k] # 産毛のある縁どりは手と一緒に動かす
            m=cv2.dilate(a.reshape(H//2,2,W//2,2).max((1,3)),np.ones((3,3))); s.em=(no&(m<.004)).astype(np.uint8) # 何も写っていない所
        if sheet:
            X=np.dstack([z,dn,dp]).astype(np.float32); ok=~no; zf=np.where(ok,z,back).astype(np.float32); zf=cv2.medianBlur(zf,3); sk=ok&(np.abs(zf-cv2.GaussianBlur(zf,(0,0),2.))<.035); el=lambda n: cv2.getStructuringElement(cv2.MORPH_ELLIPSE,(n,n)); sk=cv2.morphologyEx(sk.astype(np.uint8),cv2.MORPH_OPEN,el(11)); sk=cv2.dilate(sk,el(7))&ok # なめらかな面(肌)は、もとの動きのまま
            k0=np.where(ok,np.where(sk>0,.03,1.),0).astype(np.float32); Y=np.zeros_like(X); Wt=np.zeros_like(k0)
            for q in (sheet,sheet*4,sheet*16): # 細かい所から順に、まだ埋まっていない所を広いならしで埋める
                n=max(1,int(q//6)); sz=(W//2//n,H//2//n); f=lambda a: cv2.GaussianBlur(cv2.resize(a,sz,interpolation=cv2.INTER_AREA) if n>1 else a,(0,0),q/n); g=lambda a: cv2.resize(a,(W//2,H//2),interpolation=cv2.INTER_LINEAR) if n>1 else a; w=g(f(k0)); v=np.dstack([g(f(X[...,c]*k0)) for c in range(7)])/np.maximum(w,1e-4)[...,None]; t=np.clip(w/.25,0,1)*(1-Wt); Y+=v*t[...,None]; Wt+=t
            Y+=(1-Wt)[...,None]*((X*k0[...,None]).sum((0,1))/max(k0.sum(),1)); ws=cv2.GaussianBlur(sk.astype(np.float32),(0,0),1.)[...,None]*(sk>0)[...,None]; Xm=np.dstack([cv2.medianBlur(X[...,c].copy(),3) for c in range(7)]); Y=Y*(1-ws)+Xm*ws; s.sk=sk; z=Y[...,0]; dn=Y[...,1:4].copy(); dp=Y[...,4:7].copy(); no=np.zeros_like(no); s.em[:]=0
        m3=lambda q: cv2.medianBlur(np.ascontiguousarray(q,np.float32),3); zr=np.ascontiguousarray(z,np.float32); z,dn,dp=m3(z),m3(dn),m3(dp); s.nr=soft or 2; s.hm=s.zb=None
        if hair:
            J=np.empty(z.shape,np.int64); _hair(zr,z,hair,40,np.empty(z.shape,np.uint8),J); m=(J>=0)&(s.em==0)
            if m.any(): s.zb=z.copy(); j=J[m]; z[m]=z.ravel()[j]; dn[m]=dn.reshape(-1,3)[j]; dp[m]=dp.reshape(-1,3)[j]; s.hm=m # zb: 霧の計算には、うしろの地面の奥行きを使う
        if soft: z,dn,dp=settle(z,dn,dp)
        s.im=np.ascontiguousarray(s.im,np.float32); s.op=np.ones(z.shape,np.uint8) if s.im.shape[2]==3 else (s.im[...,3].reshape(H//2,2,W//2,2).min((1,3))>.99).astype(np.uint8); s.op=np.ones_like(s.op) if sheet else s.op; s.z=z.astype(np.float32)
        if far and s.im.shape[2]==4: q=s.z.copy(); s.zb=(q if s.zb is None else s.zb) if _crest(s.z,s.op,float(far),12,45) else s.zb
        s.no=no; s.dn=np.ascontiguousarray(dn,np.float32); s.dp=np.ascontiguousarray(dp,np.float32); s.I=None
    def rim(s): # 動きのちがう面のさかい目では、うしろの面に手前の色がにじんでいる。その帯は、少し外側の色で塗り直す(rims)。塗り直せない所は、もう1枚を使う(背景のない切り抜きの画には使わない)
        s.rp=None
        full=s.em.mean()<=.002
        if not full and s.cut==0: return
        S=np.zeros(s.z.shape,np.uint8); (_rim2 if s.roll else _rim)(s.z,s.dn,s.dp,s.em,float(s.f),S)
        if not S.any(): return
        el=lambda n: cv2.getStructuringElement(cv2.MORPH_ELLIPSE,(n,n)); q=el(11); Rm=cv2.dilate(S,el(9))>0; zz=s.z.ravel()[s.I]; sd=np.empty(S.shape,np.uint8); _side(s.z,s.dn,s.dp,s.em,s.I,Rm,5,sd); far=sd==2; near=sd==1; bad=(cv2.dilate(S,el(7))>0)&~far&~near; D0=4.6; h,w=S.shape
        it=(~Rm)&(cv2.dilate(near.astype(np.uint8),el(5))>0) # 手前の面の縁は、すぐ内側の画素と同じ動きにする(縁の画素の動きにはまざりがあり、とげになる)
        if it.any() and not s.roll: _,lb=cv2.distanceTransformWithLabels((~it).astype(np.uint8),cv2.DIST_L2,5,labelType=cv2.DIST_LABEL_PIXEL); jy,jx=np.nonzero(it); L=np.zeros(lb.max()+1,np.int64); L[lb[jy,jx]]=np.arange(len(jy)); py,px=np.nonzero(near); k=L[lb[py,px]]; ok=(np.abs(s.z[jy[k],jx[k]]/zz[py,px]-1)<.03)&(np.hypot(jy[k]-py,jx[k]-px)<14); s.I[py[ok],px[ok]]=(jy[k]*w+jx[k])[ok]
        if not full: return
        if near.any() and far.any():
            ds,lb=cv2.distanceTransformWithLabels((~near).astype(np.uint8),cv2.DIST_L2,5,labelType=cv2.DIST_LABEL_PIXEL); iy,ix=np.nonzero(near); L=np.zeros(lb.max()+1,np.int64); L[lb[iy,ix]]=np.arange(len(iy)); fy,fx=np.nonzero(far&(ds<D0)); n=L[lb[fy,fx]]; vy=(fy-iy[n]).astype(np.float32); vx=(fx-ix[n]).astype(np.float32); d=np.maximum(np.hypot(vy,vx),.5); k=(D0-np.minimum(d,D0))*1.5/d; qy=fy+vy*k; qx=fx+vx*k; a=np.clip(np.rint(qy).astype(int),0,h-1); b=np.clip(np.rint(qx).astype(int),0,w-1); ok=(ds[a,b]>D0*.8)&(qy>1)&(qx>1)&(qy<h-2)&(qx<w-2); bad[fy[~ok],fx[~ok]]=True; fy,fx,qy,qx=fy[ok],fx[ok],qy[ok],qx[ok]; s.cf[fy,fx]=1.
            ny,nx=np.nonzero(near&(cv2.dilate(S,el(7))>0)&(not s.roll)); ry,rx=np.r_[fy,ny],np.r_[fx,nx]; rg=lambda D: np.sqrt(sum((cv2.dilate(c,q)-cv2.erode(c,q))**2 for c in cv2.split(D)))[ry,rx]*s.f/s.z[ry,rx]
            I=np.concatenate([(2*fy+a)*W+2*fx+b for a in (0,1) for b in (0,1)]); Y=np.concatenate([2*qy+a for a in (0,1) for b in (0,1)]); X=np.concatenate([2*qx+b for a in (0,1) for b in (0,1)]); j=Y.astype(int); i=X.astype(int); v=(Y-j)[:,None].astype(np.float32); u=(X-i)[:,None].astype(np.float32); m=s.im; c=(m[j,i]*(1-u)+m[j,i+1]*u)*(1-v)+(m[j+1,i]*(1-u)+m[j+1,i+1]*u)*v; s.rp=(I,m.reshape(-1,m.shape[2])[I].copy(),c,rg(s.dn),rg(s.dp),ry*w+rx,s.cf[ry,rx].copy())
        s.cf[bad]*=.003
    def rims(s,g,nx): # g: 静止画の時刻からの動きの割合。手前の面が離れたぶんだけ、塗り直した色にする。遠く離れたら、もう1枚を使う
        if s.rp is None: return 0.
        I,a,b,n,p,h,c=s.rp; d=(n if nx else p)*g; k=np.tile(np.clip((d[:len(I)//4]-1.)/4.,0,1),4)[:,None].astype(np.float32); s.im.reshape(-1,s.im.shape[2])[I]=a+(b-a)*k; s.cf.ravel()[h]=c*(1.-.997*ss(10.,30.,d)); return float(np.percentile(d,90))
    def ready(s): # 奥行きを直しおえてから、1回だけ
        if s.I is None: s.I=np.empty(s.z.shape,np.int32); _near(s.z,s.nr,s.I); w=s.z.shape[1]; s.cf=np.where((s.I!=np.arange(s.I.size,dtype=np.int32).reshape(s.I.shape))&~s.no,.04,1.).astype(np.float32); _split(s.z,s.dn,s.dp,s.em,float(s.f),s.I,s.cf); s.rim(); s.cf[s.hm if s.hm is not None else np.zeros(s.z.shape,bool)]=1.5; s.P=np.ascontiguousarray(world(s),np.float32); s.fr=np.pad(((s.op==0)&(s.em==0)).astype(np.uint8),PD,mode='edge'); s.still=max(float(np.abs(s.dn).max()),float(np.abs(s.dp).max()))<1e-7
        return s
@njit(**FM)
def _fetch2(P,D,M,f,sh,zb,DB,F,out,ok): # _fetch と同じ。ただし、同じ点が本当に写っている所だけ(奥行きに加えて、動きも合うこと)。ok: 写っていたか
    h,w=zb.shape
    for y in prange(h):
        for x in range(w):
            a=P[y,x,0]+D[y,x,0]; b=P[y,x,1]+D[y,x,1]; c=P[y,x,2]+D[y,x,2]; z=-(M[2,0]*a+M[2,1]*b+M[2,2]*c+M[2,3]); o=z>1e-3
            if o: i=int(((M[0,0]*a+M[0,1]*b+M[0,2]*c+M[0,3])/z*f+w-sh[0])*.5); j=int((-(M[1,0]*a+M[1,1]*b+M[1,2]*c+M[1,3])/z*f+h+sh[1])*.5); o=0<=i<w and 0<=j<h and abs(zb[j,i]-z)<z*.02
            if o:
                e=g=0.
                for k in range(3): e+=(D[y,x,k]+DB[j,i,k])**2; g+=D[y,x,k]**2
                o=e<.0225*g+(2e-4*z)**2
            ok[y,x]=o
            for k in range(3): out[y,x,k]=F[j,i,k] if o else D[y,x,k]
def spread(v,D,ok): # もう1枚に写っていない点の速さ: すぐとなりの、写っている点と同じ速さの変わり方にする(平均の速さにすると、曲がる指先だけがずれて、輪が切れて見えた)
    n=np.sqrt((D*D).sum(-1)); w=np.where(ok,n*n,0).astype(np.float32); m=float(w.max())
    if m<1e-12: return v
    w/=m; e=np.where(ok[...,None],(v-D)/np.maximum(n,1e-9)[...,None],0).astype(np.float32); q=np.dstack([e*w[...,None],w]); P=[q]
    while min(P[-1].shape[:2])>12: P.append(cv2.pyrDown(P[-1]))
    o=P[-1][...,:3]/np.maximum(P[-1][...,3:],1e-9)
    for q in P[-2::-1]: u=cv2.resize(o,(q.shape[1],q.shape[0]),interpolation=cv2.INTER_LINEAR); o=(q[...,:3]+3e-4*u)/(q[...,3:]+3e-4)
    return np.where(ok[...,None],v,D+np.clip(o,-1.5,2.5)*n[...,None]).astype(np.float32)
def world(K): h,w=H//2,W//2; u=(np.arange(w,dtype=np.float32)+.5)*2-W/2+K.sx; v=(np.arange(h,dtype=np.float32)+.5)*2-H/2-K.sy; P=np.stack([(u[None]/K.f)*K.z,-(v[:,None]/K.f)*K.z,-K.z],-1); Mi=np.linalg.inv(K.M).astype(np.float32); return P@Mi[:3,:3].T+Mi[:3,3]
def herm(a,b,m0,m1,h,u): return a+(b-a)*(u*u*(3-2*u))+h*(m0*(u-2*u*u+u**3)+m1*(u**3-u*u))
def slope(p,a,n,hp,hn): # 前後の点から、その点での速さ
    if p is None and n is None: return 0.*a
    if p is None: return (n-a)/hn
    if n is None: return (a-p)/hp
    return ((n-a)/hn*hp+(a-p)/hp*hn)/(hp+hn)
def calm(v,p,n,hp,hn,k): # 止まっているものが急に動き出すとき、動く前に逆へ振れないように、速さを、前後の遅いほうの k 倍までにする
    N=lambda a: np.sqrt((a*a).sum(-1)); return v*np.minimum(1.,k*np.minimum(N(p)/hp,N(n)/hn)/np.maximum(N(v),1e-9))[...,None]
E0=np.zeros((1,1,3),np.float32); NK0=np.zeros((1,1),np.uint8)
def unseen(m,f,b): U,V,D=m; return ((f|(D>1e29)|((U>-1e7)&((U<2)|(U>W-2)|(V<2)|(V>H-2)))).astype(np.uint8)*b).astype(np.uint8) # この静止画には写っていない所(人のかげ・画の外)に、目じるし b
class Seq: # 静止画の列。frame(t) で間のコマ。bg(M,f,t) → 背景。live(P,t) → その瞬間のゆれ
    def __init__(s,name,times,bg=None,live=None,rl=True,dof=None,far=0,lim=0,mir=False,gr=False,nk=0,bk=None,**k): s.nk=nk; s.bk=bk; s.mir=bool(mir); s.gr=gr or 'GRALL' in os.environ; s.lim=lim; s.far=far or 1e9; k={**k,'far':far} if far else k; s.rl=rl; s.dof=dof; s.live=live; s.name=name; s.t=[t for t in times if os.path.exists(f'{KF}{name}_{t:g}.npz')] if 'KF' not in os.environ else sorted(float(os.path.basename(p)[len(name)+1:-4]) for p in glob.glob(f'{KF}{name}_*.npz')); s.k=k; s.c={}; s.v={}; s.bg=bg; s.o=None; s.cs=None
    def key(s,i):
        if i not in s.c:
            for j in list(s.c):
                if abs(j-i)>1: del s.c[j]
            k=s.k
            if isinstance(k.get('roll'),tuple): k={**k,'roll':any(a<=s.t[i]<=b for a,b in k['roll'])} # 指を曲げている時刻の静止画だけ
            s.c[i]=Key(f'{KF}{s.name}_{s.t[i]:g}.npz',**k)
        return s.c[i]
    def camera(s,i,u): # カメラの通り道。静止画の時刻では、描いたときのカメラとぴったり同じ
        if s.cs is None:
            s.cs=[]
            for t in s.t: c=np.load(f'{KF}{s.name}_{t:g}.npz')['cam']; q=W/c[17]; M=c[:16].reshape(4,4); s.cs.append((M[:3,:3],np.r_[-M[:3,:3].T@M[:3,3],c[16]*q,c[19]*q,c[20]*q]))
        n=len(s.t); g=lambda j: j if 0<=j<n else None; J=[g(i-1),i,g(i+1),g(i+2)]; T=s.t
        if J[2] is None: R,c=s.cs[i]; M=np.eye(4); M[:3,:3]=R; M[:3,3]=-R@c[:3]; return M,c[3],c[4:6]
        R0=s.cs[i][0]; v=[None if j is None else np.r_[Ro.from_matrix(s.cs[j][0]@R0.T).as_rotvec(),s.cs[j][1]] for j in J]; h=T[i+1]-T[i]; hp=T[i]-T[i-1] if J[0] is not None else 1.; hn=T[i+2]-T[i+1] if J[3] is not None else 1.
        q=herm(v[1],v[2],slope(v[0],v[1],v[2],hp,h),slope(v[1],v[2],v[3],h,hn),h,u); R=Ro.from_rotvec(q[:3]).as_matrix()@R0; M=np.eye(4); M[:3,:3]=R; M[:3,3]=-R@q[3:6]; return M,q[6],q[7:9]
    def speed(s,i,A,B): # この区間の始めと終わりの速さ×長さ。A から見たもの、B から見たもの
        if i not in s.v:
            T=s.t; n=len(T); h=T[i+1]-T[i]; g=lambda K,hp,hn: (lambda v: calm(v,K.dp,K.dn,hp,hn,s.lim) if s.lim else v)(slope(K.dp,0*K.dn,K.dn,hp,hn)); a0=(g(A,T[i]-T[i-1],h) if i else A.dn/h)*h; b1=(g(B,h,T[i+2]-T[i+1]) if i+2<n else -B.dp/h)*h; a0,b1=np.ascontiguousarray(a0,np.float32),np.ascontiguousarray(b1,np.float32); a1=np.empty_like(a0); b0=np.empty_like(a0)
            sa=np.array([A.sx,A.sy]); sb=np.array([B.sx,B.sy])
            if s.k.get('roll'): ok=np.zeros(A.z.shape,np.bool_); _fetch2(A.P,A.dn,B.M,B.f,sb,B.z,B.dp,b1,a1,ok); a1=np.ascontiguousarray(spread(a1,A.dn,ok)); _fetch2(B.P,B.dp,A.M,A.f,sa,A.z,A.dn,a0,b0,ok); b0=np.where(ok[...,None],b0,-B.dp); b0=np.ascontiguousarray(spread(b0,-B.dp,ok))
            else: _fetch(A.P,A.dn,B.M,B.f,sb,B.z,b1,a1); _fetch(B.P,B.dp,A.M,A.f,sa,A.z,a0,b0); m=np.abs(b0-B.dp)<1e-12; b0=np.where(m,-B.dp,b0).astype(np.float32)
            s.v={i:(a0,a1,b0,b1)}
        return s.v[i]
    def feather(s): # ピントの外れた面の輪郭を、静止画と同じくらいぼかす。dof: (ぼけの係数, ピントの合う点)
        k,F=s.dof; M=s.cam[0]; zf=float(np.linalg.norm(M[:3,:3]@np.array(F)+M[:3,3])); el=lambda n: cv2.getStructuringElement(cv2.MORPH_ELLIPSE,(n,n)); z=cv2.erode(s.do,el(9)); m=((s.E.reshape(H//2,2,W//2,2).max((1,3))>0)&(k*np.abs(z-zf)/(z*zf)>3.5)&(z<1e5)).astype(np.float32); m=cv2.GaussianBlur(cv2.dilate(m,el(9)),(0,0),1.6); m=cv2.resize(m,(W,H),interpolation=cv2.INTER_LINEAR)[...,None]; s.o[:]=s.o*(1-m)+cv2.GaussianBlur(s.o,(0,0),2.8)*m
    def frame(s,t,zx=1.,ox=0.,oy=0.):
        T=s.t; n=len(T); i=int(np.clip(np.searchsorted(T,t,side='right')-1,0,max(0,n-2))); u=float(np.clip((t-T[i])/(T[i+1]-T[i]),0,1)) if n>1 else 0.; A=s.key(i).ready(); B=s.key(min(i+1,n-1)).ready(); nc=A.im.shape[2]; M,f,sh=s.camera(i,u); s.cam=(M,f)
        if s.o is None or s.o.shape[2]!=nc: s.o=np.empty((H,W,nc),np.float32); g=(H//2+2*PD,W//2+2*PD); s.g=[np.empty(g,np.float32) for _ in range(3)]; s.m=[[np.empty((H,W),np.float32) for _ in range(3)] for _ in range(2)]; s.w=[np.empty((H,W),np.float32) for _ in range(3)]; s.gd=[np.empty(g,np.float32) for _ in range(3)]; s.vl=[np.zeros((H//2,W//2,2),np.float32) for _ in range(2)]; s.vo=np.zeros((H//2,W//2,2),np.float32); s.do=np.zeros((H//2,W//2),np.float32); s.E=np.zeros((H,W),np.uint8); s.m2=[[np.empty((H,W) if nc==4 else (1,1),np.float32) for _ in range(3)] for _ in range(2)]
        L=s.live or (lambda P,t: None); zo=np.array([zx,ox,oy]); sh=np.asarray(sh,float); still=A.still and B.still; h01=u*u*(3-2*u); h10=u-2*u*u+u**3; h11=u**3-u*u; a0,a1,b0,b1=(E0,)*4 if still or n<2 else s.speed(i,A,B)
        hd=1/96.; ud=u+hd/(T[i+1]-T[i]) if n>1 else 0.; Md,fd,shd=s.camera(i,ud); shd=np.asarray(shd,float); hh=lambda u: (u*u*(3-2*u),u-2*u*u+u**3,u**3-u*u); g01,g10,g11=hh(ud); top=0.
        for K,tk,D,v0,v1,k0,kd,m,vl,m2 in ((A,T[i],A.dn,a0,a1,h01,g01,s.m[0],s.vl[0],s.m2[0]),(B,T[min(i+1,n-1)],B.dp,b0,b1,1-h01,1-g01,s.m[1],s.vl[1],s.m2[1])):
            e=L(K.P,t); ed=E0
            if e is None: e=E0
            else: z0=L(K.P,tk); e=np.ascontiguousarray(e-z0,np.float32); ed=np.ascontiguousarray(L(K.P,t+hd)-z0,np.float32)
            _move(K.P,D,v0,v1,e,np.array([0.,0.,0.] if still else [k0,h10,h11]),M,float(f),sh,zo,K.I,K.em,*s.g); _raster(*s.g,K.fr,*m,*m2,5.5,s.mir); _move(K.P,D,v0,v1,ed,np.array([0.,0.,0.] if still else [kd,g10,g11]),Md,float(fd),shd,zo,K.I,K.em,*s.gd); q=np.s_[PD:-PD,PD:-PD]; np.subtract(s.gd[0][q],s.g[0][q],out=vl[...,0]); np.subtract(s.gd[1][q],s.g[1][q],out=vl[...,1]); vl*=2; vl[K.em>0]=0
        if s.bk and s.bk[0]<=t<s.bk[1]: # 片方の静止画に本物の背景が見えている所を、もう片方の「引きのばした面」でふさがない(手首と親指のすき間が、一瞬で小さくなって見えた)
            q_=[]
            for (a_,b_,K_) in ((s.m[0],s.m[1],A),(s.m[1],s.m[0],B)): al=K_.op if K_.op.shape==(H,W) else cv2.resize(K_.op.astype(np.float32),(W,H),interpolation=cv2.INTER_LINEAR); q_.append((a_[2]>=9e5)&(a_[2]<1e29)&(filled(b_)>0)&(al<.1))
            for (b_,b2),q in zip(((s.m[1],s.m2[1]),(s.m[0],s.m2[0])),q_): b_[0][q]=-1e8; b_[1][q]=0.; b_[2][q]=9.5e5; b2[2][q]=1e30
            if 'PLN' in os.environ: print('背景を見せた画素',[int(q.sum()) for q in q_],A.op.shape,float(A.op.max()))
        dA=A.rims(h01,True); dB=B.rims(1-h01,False) # いちばん近い静止画からの、手前の面の動き(画素)
        ho=np.empty(H,np.int64); m0,m1=s.m; R,Q,G=s.w; gr=(s.mir or s.gr) and not still and not os.environ.get('NOGR'); fa,fb=(m0[0]>SH*.5,m1[0]>SH*.5) if gr or s.nk else (None,None); s.st=far_state(m0,m1,s.m2,float(s.nk)) if s.nk and not still and nc==4 and 'NOGR' not in os.environ else None; NK=NK0 if s.st is None else unseen(m0,fa,1)|unseen(m1,fb,2); hd_=((fa|(m0[2]>1e29))&(fb|(m1[2]>1e29))&(fa|fb)).astype(np.uint8) if gr or s.st is not None else None; _share(*m0,A.cf,A.op,*m1,B.cf,B.op,(1-u)**2*(1+2*u)+1e-4,h01+1e-4,s.far,R,Q,G,*s.vl,s.vo,s.do); q=lambda I: cv2.GaussianBlur(I,(0,0),2.5); G=q(G)/np.maximum(q(Q),1e-4); (_mix3 if nc==3 else _mix4)(A.im,B.im,*m0[:2],*m1[:2],R,Q,G,s.o,ho)
        if ho.sum(): fill(s.o,ho)
        if not still and s.rl: relight(s.o,A.im,B.im,m0,m1,R,Q,G,(1-u)**2*(1+2*u),h01,*((s.rl,1-float(ss(8.,24.,min(dA,dB)))) if s.rl is not True else ()))
        if s.st is not None and not gr: D_=np.where(R>=.5,m0[2],m1[2]); ground(s.o,on_plane(hd_,D_,s.st,(m0[2],m1[2]),float(s.nk)),D_)
        if gr: ground(s.o,hd_,np.where(R>=.5,m0[2],m1[2])) # 前後どちらでも隠れている地面
        if not still: _seam1(*m0[:2],*m1[:2],R,s.E,ho)
        if nc==4:
            fr=lambda N,lo,hi: _fringe(s.o,A.im,B.im,m0[2],*s.m2[0],m1[2],*s.m2[1],R,(1-u)**2*(1+2*u),h01,*s.vl,s.vo,s.do,N,lo,hi)
            if NK is NK0: fr(NK,0.,1e30)
            else: fr(NK,s.nk,1e30); rows(s.o,*s.st,R,np.where(R>=.5,m0[2],m1[2]),s.nk); fr(NK0,0.,s.nk) # 遠くの縁 → 人のかげの地平線をつなぐ → 手前の縁(毛)
        if not still: of=np.r_[0,np.cumsum(ho)]; of[-1] and _seam2(s.o,s.E,ho,of,np.empty((of[-1],nc),np.float32)) # すけた縁を重ねてからなじませる(先にやると輪郭の内側に細い線が出る)
        if s.dof and not still: s.feather()
        TV=np.zeros((-(-H//32),-(-W//32),2),np.float32); _tiles(s.vo,TV); s.fast=float(np.hypot(TV[...,0],TV[...,1]).max())
        if s.fast>1.3:
            if getattr(s,'o2',None) is None or s.o2.shape!=s.o.shape: s.o2=np.empty_like(s.o)
            _blur(s.o,s.vo,s.do,TV,s.o2); s.o,s.o2=s.o2,s.o
        if nc==3: return s.o.copy()
        return over(s.o,s.bg(*s.cam,t) if s.bg else np.zeros((H,W,3),np.float32))
@njit(**FM)
def over(F,B):
    o=np.empty_like(B)
    for y in prange(F.shape[0]):
        for x in range(F.shape[1]):
            a=1-min(max(F[y,x,3],0.),1.)
            for c in range(3): o[y,x,c]=F[y,x,c]+a*B[y,x,c]
    return o
