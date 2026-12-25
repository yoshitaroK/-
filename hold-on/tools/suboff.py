"""渡す用の MP4 の字幕を「はじめは消えている」にする(ffmpeg は、字幕が1つだけだと必ず「表示」の印を付けるため)。python3 suboff.py ファイル...  中身はそのまま、印の1ビットだけを書きかえる"""
import sys,struct
def boxes(f,a,b): # a から b までの箱: (種類, 中身の始まり, 終わり)
    while a+8<=b:
        f.seek(a); n,k=struct.unpack('>I4s',f.read(8)); h=8
        if n==1: n=struct.unpack('>Q',f.read(8))[0]; h=16
        if n==0: n=b-a
        if n<h: return
        yield k,a+h,a+n; a+=n
def sub(f,a,b,*path): # 入れ子をたどる
    if not path: return [(a,b)]
    return [r for k,x,y in boxes(f,a,b) if k==path[0] for r in sub(f,x,y,*path[1:])]
for p in sys.argv[1:]:
    with open(p,'r+b') as f:
        f.seek(0,2); n=f.tell(); c=0
        for a,b in sub(f,0,n,b'moov',b'trak'):
            h=sub(f,a,b,b'mdia',b'hdlr')[0][0]; f.seek(h+8); kind=f.read(4)
            t=sub(f,a,b,b'tkhd')[0][0]; f.seek(t); v=struct.unpack('>I',f.read(4))[0]
            if kind in (b'sbtl',b'text',b'subt') and v&1: f.seek(t); f.write(struct.pack('>I',v&~1)); c+=1
        print(p.split('/')[-1],'字幕を消した状態に',c)
