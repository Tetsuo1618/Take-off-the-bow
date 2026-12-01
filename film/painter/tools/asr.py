import sherpa_onnx,numpy as np,json,sys
M="/tmp/claude-0/mdl/sherpa-onnx-nemo-parakeet-tdt-0.6b-v2-int8/"
rec=sherpa_onnx.OfflineRecognizer.from_transducer(encoder=M+"encoder.int8.onnx",decoder=M+"decoder.int8.onnx",joiner=M+"joiner.int8.onnx",tokens=M+"tokens.txt",model_type="nemo_transducer",num_threads=4)
a=np.frombuffer(open(sys.argv[1],"rb").read(),dtype=np.int16).astype(np.float32)/32768
sr=16000; win=20; hop=15
out=[]
for st in np.arange(0,len(a)/sr,hop):
  seg=a[int(st*sr):int((st+win)*sr)]
  s=rec.create_stream(); s.accept_waveform(sr,seg); rec.decode_stream(s)
  r=s.result
  toks=[{"t":float(st+t),"tok":k} for t,k in zip(r.timestamps,r.tokens)]
  out.append({"st":float(st),"text":r.text,"toks":toks})
  print(f"{st:6.1f} {r.text}",flush=True)
json.dump(out,open(sys.argv[2],"w"))
