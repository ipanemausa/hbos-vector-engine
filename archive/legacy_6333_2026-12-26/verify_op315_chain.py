import hashlib, json, re, os, urllib.request, urllib.error
root = r"C:\Users\ipane\hbos-deploy\hbos-vector-engine"
p = os.path.join(root, "logs", "hbos-approvals-op315-20261019-110133.txt")
lines = open(p, encoding="utf-8-sig").read().splitlines()
genesis = hashlib.sha256(b"HBOS-op315-2026-09-26-genesis").hexdigest()[:16]
print("genesis computed:", genesis, "| header:", lines[0].split("genesis=")[-1])
prev = genesis; ok = True; n = 0; fails = []
for l in lines[1:]:
    i, ph, ly, act, gate, meth, ts, h, pv = l.split("|")
    exp = hashlib.sha256(f"op315|{ph}|{ly}|{act}|{gate}|{ts}|{prev}".encode()).hexdigest()[:16]
    if exp != h or pv != prev:
        ok = False; print("BREAK at", i, exp, h, pv, prev)
    if gate == "FAIL": fails.append((i, ly, act))
    prev = h; n += 1
print("entries:", n, "| chain_valid:", ok, "| head:", prev, "| FAILS:", fails)

# env var NAMES only (no values)
for f in (".env", ".env.local"):
    fp = os.path.join(root, f)
    if os.path.exists(fp):
        names = [re.split("=", x, 1)[0] for x in open(fp, encoding="utf-8", errors="ignore") if "=" in x and not x.startswith("#")]
        print(f, "vars:", [x for x in names if re.search("LLM|HBOS|KIRO|QDRANT|PROXY", x, re.I)])

def probe(url, key=None):
    req = urllib.request.Request(url)
    if key: req.add_header("Authorization", "Bearer " + key)
    try:
        r = urllib.request.urlopen(req, timeout=5); d = json.load(r)
        return r.status, len(d.get("data", d.get("collections", [])) if isinstance(d, dict) else d)
    except urllib.error.HTTPError as e: return e.code, None
    except Exception as e: return "ERR", str(e)[:80]
print("3001 no-auth:", probe("http://127.0.0.1:3001/v1/models"))
print("10088 no-auth:", probe("http://127.0.0.1:10088/v1/models"))
print("qdrant:", probe("http://127.0.0.1:6333/collections"))
