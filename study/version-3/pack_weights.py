"""Ten exam networks -> one safetensors file at half precision; writes its fingerprint into the tool."""
import torch, hashlib; from safetensors.torch import save_file
D="D:/Research Data/CAA Tissue Explorer/caa-detector/v3/"; R="E:/CAA Tissue Explorer/release/caa-detector/"; o={}
for a in "AB":
    for k in range(5):
        for n,t in torch.load(D+f"{a}{k}_final.pth",weights_only=True,map_location="cpu").items(): o[f"{a}{k}.{n}"]=(t.half() if t.is_floating_point() else t).contiguous().clone()
f=R+"weights/caa-detector-v0.3.safetensors"; save_file(o,f,metadata={"name":"CAA Detector 0.3","author":"Christopher DeRiseis","use":"Research only. Not for diagnosis."}); h=hashlib.sha256(open(f,"rb").read()).hexdigest(); s=open(R+"caa_detect.py",encoding="utf-8").read(); import re; s=re.sub(r'WEIGHTS_SHA256 = "[^"]*"',f'WEIGHTS_SHA256 = "{h}"',s); open(R+"caa_detect.py","w",encoding="utf-8").write(s); print(h,round(len(open(f,"rb").read())/1e6),"MB",len(o),"parts")
