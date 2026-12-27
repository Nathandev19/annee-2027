# Compare une vidéo aux références : python3 mesures.py VIDEO.mp4 (débit, plans par minute, mouvement, volume, accroche et chute)
import subprocess,sys,json,numpy as np,os
v=sys.argv[1]; n=os.path.basename(v)[:-4]; d=os.path.dirname(v)
W,H,F=90,160,10
r=subprocess.run(['ffmpeg','-v','error','-i',v,'-vf',f'fps={F},scale={W}:{H}','-pix_fmt','rgb24','-f','rawvideo','-'],capture_output=True).stdout
a=np.frombuffer(r,np.uint8).reshape(-1,H,W,3).astype(np.int16)
dif=np.abs(np.diff(a,axis=0)).mean((1,2,3)); D=len(a)/F
# changement d'image : fort écart sur 0,3 s, espacé d'au moins 0,5 s
g=np.abs(a[3:]-a[:-3]).mean((1,2,3)); c=[];last=-9
for i in np.argsort(-g):
    if g[i]<22: break
    if all(abs(i-j)>=6 for j in c): c.append(i)
s=subprocess.run(['ffmpeg','-v','error','-i',v,'-ac','1','-ar','16000','-f','s16le','-'],capture_output=True).stdout
x=np.frombuffer(s,np.int16)/32768; w=x[:len(x)//800*800].reshape(-1,800); db=20*np.log10(np.sqrt((w**2).mean(1))+1e-6)
subprocess.run(['ffmpeg','-v','error','-y','-i',v,'-vn','-ac','1','-b:a','48k',f'{d}/{n}.mp3'])
j=json.loads(subprocess.run(['curl','-s','https://api.openai.com/v1/audio/transcriptions','-H','Authorization: Bearer sk-dummy','-F',f'file=@{d}/{n}.mp3','-F','model=whisper-1','-F','language=fr','-F','response_format=verbose_json','-F','timestamp_granularities[]=word'],capture_output=True).stdout)
ws=j.get('words') or []; json.dump(j,open(f'{d}/{n}.json','w'))
if not ws: print(n,str(j)[:200]); sys.exit()
L=subprocess.run(['ffmpeg','-i',v,'-vn','-af','ebur128','-f','null','-'],capture_output=True,text=True).stderr.split('I:')[-1].split('LUFS')[0].strip()
gaps=[b['start']-a_['end'] for a_,b in zip(ws,ws[1:])]
print(f"{n:11} {D:5.0f}s mots/min {len(ws)/D*60:4.0f} | plans/min {len(c)/D*60:4.1f} (3 prem. s: {sum(1 for i in c if i<30)}) | mouvement {dif.mean():.2f}, 5 prem. s {dif[:50].mean():.2f}, images figées {100*(dif<.15).mean():.0f}% | voix début {ws[0]['start']:.2f}s, pause max {max(gaps):.2f} | volume {L} fond p10 {np.percentile(db,10):.0f} dB méd {np.median(db):.0f}")
print('    0-8s:',' '.join(q['word'] for q in ws if q['start']<8),'\n    fin:',' '.join(f"{q['word']}" for q in ws if q['start']>D-9))
