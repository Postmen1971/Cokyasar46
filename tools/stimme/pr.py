import soundfile as sf,numpy as np,sherpa_onnx as S
from scipy.signal import resample_poly
D='sherpa-onnx-whisper-turbo/turbo-'
R=S.OfflineRecognizer.from_whisper(encoder=D+'encoder.int8.onnx',decoder=D+'decoder.int8.onnx',tokens=D+'tokens.txt',language='de',num_threads=2)
def hoer(a,r):
    s=R.create_stream();s.accept_waveform(16000,np.concatenate([resample_poly(a,16000,r),np.zeros(24000)]).astype(np.float32));R.decode_stream(s);return s.result.text
def f0(a,r):
    a=resample_poly(a,16000,r);o=[]
    for i in range(0,len(a)-640,320):
        x=a[i:i+640]*np.hanning(640)
        if np.sqrt((x**2).mean())<.02:continue
        c=np.correlate(x,x,'full')[639:];k=c[40:230].argmax()+40
        if c[k]>.45*c[0]:o.append(16000/k)
    return np.array(o)
if __name__=='__main__':
    for i in range(10):
        a,r=sf.read(f'p{i}.wav');p=f0(a,r);print(i,'F0 %.0f'%np.median(p),'Spanne %.1f HT'%(12*np.log2(np.percentile(p,90)/np.percentile(p,10))),hoer(a,r))
