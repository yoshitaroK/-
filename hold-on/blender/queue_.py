"""描画の列を順番に回す: python3 queue.py  順番は $H/order.txt(空白区切り、途中で書きかえてよい)。$H/pause があれば待つ。$H/yield を作ると、いまの1枚のあとで順番を読み直す"""
import os,sys,subprocess,time; D=os.path.dirname(os.path.abspath(__file__)); HB=os.environ.get('HB','/tmp/claude-0/s/475846330181/scratchpad/h')+'/'
SP={'hand':'run_hand.py','embrace':'run_embrace.py','home':'run_home.py'}
def hold(): # 1枚ごとに呼ぶ。止める・ゆずる
    while os.path.exists(HB+'pause'): time.sleep(3)
    if os.path.exists(HB+'yield'):
        try: os.remove(HB+'yield')
        except OSError: pass
        print('順番を読み直す',flush=True); sys.exit(0)
if __name__=='__main__':
    bad={}
    while True:
        did=False
        for g in open(HB+'order.txt').read().split():
            if bad.get(g,0)>=3: continue
            t0=time.time(); r=subprocess.run(['nice','-n','12',sys.executable,f'{D}/{SP[g]}' if g in SP else f'{D}/run.py']+([] if g in SP else [g]),env=dict(os.environ,ONE='1'),capture_output=True,text=True); o=r.stdout.strip(); job=[l for l in o.split('\n') if ' OK' in l or ' NG' in l]
            if job:
                with open(HB+'queue.log','a') as f: f.write(''.join(time.strftime('%H:%M ')+(l if g not in SP else g+' '+l)+'\n' for l in job))
                print('\n'.join(job),flush=True); bad[g]=bad.get(g,0)+1 if any(' NG' in l for l in job) and not any(' OK' in l for l in job) else 0; did=True; break
            if r.returncode: bad[g]=bad.get(g,0)+1; print(g,'エラー',r.stderr[-300:],flush=True)
        if not did: print('全部おわり',flush=True); break
