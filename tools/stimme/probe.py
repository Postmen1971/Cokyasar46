import sherpa_onnx as S,soundfile as sf,time,numpy as np
D='sherpa-onnx-supertonic-3-tts-int8-2026-05-11/'
c=S.OfflineTtsConfig(model=S.OfflineTtsModelConfig(supertonic=S.OfflineTtsSupertonicModelConfig(duration_predictor=D+'duration_predictor.int8.onnx',text_encoder=D+'text_encoder.int8.onnx',vector_estimator=D+'vector_estimator.int8.onnx',vocoder=D+'vocoder.int8.onnx',tts_json=D+'tts.json',unicode_indexer=D+'unicode_indexer.bin',voice_style=D+'voice.bin'),num_threads=2))
T=S.OfflineTts(c)
def sag(t,sid,sp=1.0,st=16):
    g=S.GenerationConfig();g.sid=sid;g.num_steps=st;g.speed=sp;g.extra['lang']='de';a=T.generate(t,g);return np.array(a.samples),a.sample_rate
if __name__=='__main__':
    t='Ali, hier Kommando. Truppen des Regimes sitzen in der Karl-Schurz-Straße, die Bewohner sind in Sicherheit. Markieren Sie vier Wachen mit dem Fernglas.'
    for i in range(10):
        z=time.time();a,r=sag(t,i);sf.write(f'p{i}.wav',a,r);print(i,r,round(len(a)/r,1),round(time.time()-z,1))
