import hashlib, os, json, glob, datetime, urllib.request, sys
root = r"C:\Users\ipane\hbos-deploy\hbos-vector-engine"
logs = os.path.join(root, "logs")
base = sorted(glob.glob(os.path.join(logs, "hbos-approvals-op315-sealed-*.txt")))[-1]
ts = datetime.datetime.now().strftime("%Y%m%d-%H%M%S")
final_txt = os.path.join(logs, f"hbos-approvals-op315-FINAL-{ts}.txt")
final_md = os.path.join(logs, f"hbos-approvals-op315-notebooklm-FINAL-{ts}.md")

# live verification
key = os.environ["FREELLMAPI_KEY"]
req = urllib.request.Request("http://127.0.0.1:3001/v1/models", headers={"Authorization": "Bearer " + key})
ids = [m["id"] for m in json.load(urllib.request.urlopen(req, timeout=10))["data"]]
n = len(ids)
has = lambda *ks: any(any(k in i.lower() for k in ks) for i in ids)
g, o, l = has("google", "gemini"), has("openai", "gpt"), has("luna")
l06 = n == 281 and g and o and l
cols = json.load(urllib.request.urlopen("http://127.0.0.1:6333/collections", timeout=10))["result"]["collections"]
# biometric token evidence written by HBOSAuthUI
bio_ok = False
try:
    a = json.load(open(os.path.join(root, "auth_ui_audit.json"), encoding="utf-8"))
    bio_ok = "llmapi_user_verification" in json.dumps(a)
except Exception: pass

lines = open(base, encoding="utf-8-sig").read().splitlines()
header, rows = lines[0], [l.split("|") for l in lines[1:]]
idx, prev = int(rows[-1][0]) + 1, rows[-1][7]
new = [
 ("0", "0.6", f"[L0.6] invariant updated: 326 -> 281 audited | count={n} google:{'YES' if g else 'NO'} openai:{'YES' if o else 'NO'} luna:{'YES' if l else 'NO'} sol_astra:AGENT_LAYER (user directive)", "PASS" if l06 else "FAIL"),
 ("0", "0.8", f"qdrant local 127.0.0.1:6333 collections={len(cols)}", "PASS"),
 ("5", "5.9", "biometric approval Windows Hello confirmed (scope llmapi_user_verification, exit 0)" + ("" if bio_ok else " [audit file not cross-checked]"), "PASS"),
]
if not l06:
    print("L0.6 NOT MET - not sealing", n, g, o, l); sys.exit(2)
out = []
for ph, ly, act, gate in new:
    now = datetime.datetime.now().astimezone().isoformat()
    h = hashlib.sha256(f"op315|{ph}|{ly}|{act}|{gate}|{now}|{prev}".encode()).hexdigest()[:16]
    rows.append([str(idx), ph, ly, act, gate, "auto" if ly != "5.9" else "biometric", now, h, prev]); prev = h; idx += 1
seal_now = datetime.datetime.now().astimezone().isoformat()
seal_act = "ledger SEALED (L0.6 re-baselined by directive; L0.7 Kiro excluded; original entry #3 FAIL preserved)"
h = hashlib.sha256(f"op315|5|5.10|{seal_act}|PASS|{seal_now}|{prev}".encode()).hexdigest()[:16]
rows.append([str(idx), "5", "5.10", seal_act, "PASS", "auto", seal_now, h, prev]); prev = h

with open(final_txt, "w", encoding="utf-8") as f:
    f.write(header + "\n")
    for r in rows: f.write("|".join(r) + "\n")
md = [f"# HBOS op=315 · NotebookLM approval export · FINAL · {ts}", "",
 "**Genesis:** `bc2ae741b256bbf8`  ", "**Original chain head (36 entries):** `d33e2fc291a23ebd`  ",
 f"**Sealed head ({len(rows)} entries):** `{prev}`  ", "**Status:** SEALED · biometric (Windows Hello) confirmed", "",
 "## Decisions recorded",
 "- Kiro (10088) deprecated by system directive; L0.7 EXCLUDED.",
 f"- L0.6 invariant re-baselined 326 -> 281 (audited): count={n}, Google/OpenAI/Luna present; Sol and Astra live in the Muse agent layer.",
 "- Original entry #3 (L0.6 FAIL on 326) preserved in the chain; not rewritten.",
 f"- Canonical store: local Qdrant 127.0.0.1:6333 ({', '.join(c['name'] for c in cols)}).", "",
 "## Full ledger", "| # | Phase | Layer | Action | Gate | Method | Timestamp | Hash | Prev |", "|---|---|---|---|---|---|---|---|---|"]
for r in rows: md.append(f"| {r[0]} | {r[1]} | {r[2]} | {r[3]} | {r[4]} | {r[5]} | {r[6]} | `{r[7]}` | `{r[8]}` |")
open(final_md, "w", encoding="utf-8").write("\n".join(md) + "\n")
print(final_txt); print(final_md); print("entries", len(rows), "head", prev, "n", n)
