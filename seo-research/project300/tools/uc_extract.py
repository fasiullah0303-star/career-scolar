import re, sys, hashlib, html, subprocess
sys.path.insert(0, ".")
def page(u):
    subprocess.run([sys.executable, "fetch.py", u, "--max", "10"], capture_output=True)
    t = open("/tmp/claude-0/s/240190329999/scratchpad/cache/" + hashlib.md5(u.encode()).hexdigest(), encoding="utf-8").read()
    t = re.sub(r"(?is)<(script|style|noscript|svg)\b.*?</\1>", " ", t); t = re.sub(r"(?i)</(p|div|li|h\d)>", "\n", t)
    t = html.unescape(re.sub(r"<[^>]+>", " ", t)); return "\n".join(re.sub(r"\s+", " ", l).strip() for l in t.splitlines() if l.strip())
for u in sys.argv[1:]:
    t = page(u); print("########", u[-70:])
    a = t.find("What You Will Do"); b = t.find("Who You Are"); c = t.find("How You Apply")
    print("DUTIES:", re.sub(r"\n", " | ", t[a+16:b])[:1500])
    print("WHO:", re.sub(r"\n", " | ", t[b+11:b+1100]))
    print("APPLY:", re.sub(r"\n", " | ", t[c+13:c+900]))
