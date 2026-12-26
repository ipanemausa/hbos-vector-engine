import hashlib, os, json, shutil, urllib.request, datetime
root = r"C:\Users\ipane\hbos-deploy\hbos-vector-engine"
logs = os.path.join(root, "logs")
src = os.path.join(logs, "hbos-approvals-op315-20261019-110133.txt")
ts = datetime.datetime.now().strftime("%Y%m%d-%H%M%S")
dst_txt = os.path.join(logs, f"hbos-approvals-op315-sealed-{ts}.txt")
dst_md = os.path.join(logs, f"hbos-approvals-op315-notebooklm-sealed-{ts}.md")
shutil.copyfile(src, dst_txt)  # original stays untouched

key = os.environ["FREELLMAPI_KEY"]
req = urllib.request.Request("http://127.0.0.1:3001/v1/models", headers={"Authorization": "Bearer " + key})
n = len(json.load(urllib.request.urlopen(req, timeout=10))["data"])
q = json.load(urllib.request.urlopen("http://127.0.0.1:6333/collections", timeout=10))["result"]["collections"]

rows = [l.split("|") for l in open(dst_txt, encoding="utf-8-sig").read().splitlines()[1:]]
idx = int(rows[-1][0]) + 1
prev = rows[-1][7]
new = [
 ("5", "5.8", "[L0.7] Kiro deprecated by system directive · EXCLUDED", "PASS"),
 ("0", "0.6r", f"model count re-verified with vault credential: {n} vs invariant 326 (drift {326-n}); source=freellmapi only", "FAIL" if n != 326 else "PASS"),
 ("0", "0.8", f"qdrant local 127.0.0.1:6333 canonical source; collections={len(q)}", "PASS"),
 ("5", "5.9", "biometric approval (Windows Hello) NOT captured by agent · pending user", "PENDING"),
]
out = []
for ph, ly, act, gate in new:
    now = datetime.datetime.now().astimezone().isoformat()
    h = hashlib.sha256(f"op315|{ph}|{ly}|{act}|{gate}|{now}|{prev}".encode()).hexdigest()[:16]
    line = f"{idx}|{ph}|{ly}|{act}|{gate}|auto|{now}|{h}|{prev}"
    open(dst_txt, "a", encoding="utf-8").write(line + "\n")
    out.append((idx, ph, ly, act, gate, now, h, prev)); prev = h; idx += 1

drift = n != 326
md = [f"# HBOS op=315 · NotebookLM approval export · {ts}", "",
      "**Genesis:** `bc2ae741b256bbf8`  ", "**Base chain head (36 entries, verified):** `d33e2fc291a23ebd`  ",
      f"**Extended head ({idx} entries):** `{prev}`  ",
      f"**Status:** {'SEALED WITH OPEN DRIFT (L0.6)' if drift else 'SEALED'}  ", "",
      "## Directive records", "- Kiro (10088) deprecated by system directive; L0.7 excluded (PASS).",
      "- Canonical source: local Qdrant `127.0.0.1:6333` (cloud node expired).",
      f"- FreeLLMAPI :3001 authenticated with `$env:FREELLMAPI_KEY`; catalog = **{n}** (invariant 326, delta {326-n}).",
      "- Original entry #3 (L0.6 FAIL) preserved; original ledger untouched.",
      "- Biometric (Windows Hello) approval not captured by agent: pending user.", "",
      "## Extension rows", "| # | Phase | Layer | Action | Gate | Timestamp | Hash | Prev |", "|---|---|---|---|---|---|---|---|"]
for r in out:
    md.append(f"| {r[0]} | {r[1]} | {r[2]} | {r[3]} | {r[4]} | {r[5]} | `{r[6]}` | `{r[7]}` |")
open(dst_md, "w", encoding="utf-8").write("\n".join(md) + "\n")
print(dst_txt); print(dst_md); print("n_models", n, "head", prev)
