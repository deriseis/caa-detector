"""Fetch single original slides (Tang 2019, Zenodo 1470797, CC BY 4.0) out of the big online archives. Each is checked against the archive's own checksum. usage: slides.py 4930 5001"""
import io, json, os, re, struct, subprocess, sys, time, zipfile, zlib
O = "D:/Research Data/CAA Tissue Explorer/caa-detector/slides/"
class Remote(io.RawIOBase):
    def __init__(s, u, n): s.u, s.n, s.p = u, n, 0
    def seekable(s): return True
    def readable(s): return True
    def seek(s, o, w=0): s.p = {0: o, 1: s.p + o, 2: s.n + o}[w]; return s.p
    def tell(s): return s.p
    def readinto(s, b):
        k = min(len(b), s.n - s.p)
        if k <= 0: return 0
        r = subprocess.run(["curl", "-sSL", "--fail", "--retry", "3", "-r", f"{s.p}-{s.p + k - 1}", s.u], capture_output=True).stdout; assert len(r) == k; b[:k] = r; s.p += k; return k
def index():
    d = json.loads(subprocess.run(["curl", "-sSL", "https://zenodo.org/api/records/1470797"], capture_output=True).stdout); o = {}
    for f in d["files"]:
        if f["key"].startswith(("Dataset 1", "Dataset 2")):
            u = f["links"]["self"]
            for i in zipfile.ZipFile(io.BufferedReader(Remote(u, f["size"]), 1 << 16)).infolist():
                if i.filename.endswith(".svs"): o[int(re.search(r"\d{4}", i.filename).group())] = (u, i)
    return o
def fetch(u, i):
    p = O + os.path.basename(i.filename); t = time.time()
    if os.path.exists(p) and os.path.getsize(p) == i.file_size: return print("have", p)
    h = subprocess.run(["curl", "-sSL", "--fail", "-r", f"{i.header_offset}-{i.header_offset + 29}", u], capture_output=True).stdout; assert h[:4] == b"PK\x03\x04"; a = i.header_offset + 30 + sum(struct.unpack("<HH", h[26:30]))
    q = subprocess.Popen(["curl", "-sSL", "--fail", "-r", f"{a}-{a + i.compress_size - 1}", u], stdout=subprocess.PIPE, bufsize=0); z = zlib.decompressobj(-15); c = n = 0
    with open(p + ".part", "wb") as f:
        while b := q.stdout.read(1 << 20): x = z.decompress(b); c = zlib.crc32(x, c); n += len(x); f.write(x)
        x = z.flush(); c = zlib.crc32(x, c); n += len(x); f.write(x)
    assert q.wait() == 0 and n == i.file_size and c == i.CRC, ("bad download", p, n, i.file_size); os.replace(p + ".part", p); print("ok", os.path.basename(p), round(n / 1e9, 2), "GB", round(time.time() - t), "s", flush=True)
if __name__ == "__main__":
    from concurrent.futures import ThreadPoolExecutor
    os.makedirs(O, exist_ok=True); I = index()
    with ThreadPoolExecutor(3) as ex: list(ex.map(lambda p: fetch(*I[int(p)]), sys.argv[1:]))
