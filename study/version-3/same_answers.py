"""Does the packaged tool answer exactly as the version that sat the exam? Equivalence only: nothing is tuned here. The practice pictures are in practice_tool.py."""
import sys, csv, zipfile, json, numpy as np; from pathlib import Path; from concurrent.futures import ThreadPoolExecutor
R="E:/CAA Tissue Explorer/release/caa-detector"; C="E:/CAA Tissue Explorer/caa-detector"; sys.path.insert(0,R); import caa_detect as t; import cv2, torch
D="D:/Research Data/CAA Tissue Explorer/caa-detector/"; det=t.Detector(t.get_weights()); rows=list(csv.DictReader(open(C+"/exam4/calls4.csv"))); Z=zipfile.ZipFile(D+"exam4-SEALED/tile_seg.zip"); new=[]
J=[Z.read("tile_seg/blobs/"+r["imagename"]) for r in rows]
with ThreadPoolExecutor(6) as ex:
    for i in range(0,len(rows),512): new.append(det.score_squares(list(ex.map(lambda b: cv2.imdecode(np.frombuffer(b,"u1"),1),J[i:i+512]))))
new=np.concatenate(new); old=np.array([float(r["score"]) for r in rows]); call=np.array([r["call"]=="1" for r in rows]); ch=np.flatnonzero((new>t.CUT_SQUARE)!=call); print("exam squares",len(rows),"| biggest score difference",round(float(abs(new-old).max()),4),"| answers changed",len(ch),[(rows[i]["imagename"],round(old[i],4),round(float(new[i]),4)) for i in ch],flush=True)
np.save(D+"v3/tool_scores.npy",new)
