import hashlib, json, pathlib, re, sys, subprocess
base = "https://dl.earendil.com/pi-roam/stable"
m = json.load(open(sys.argv[1])) if len(sys.argv)>1 else json.loads(
    subprocess.check_output(["curl", "-fsSL", "--retry", "3", "--max-time", "60", base+"/manifest.json"])
)
b = m["build"]
v = m["piEnv"].removesuffix("-build."+b)
if m["format"] != 2 or not re.fullmatch(r"[0-9]{12}", b) or not re.fullmatch(r"[0-9]+\.[0-9]+\.[0-9]+",v):
    raise ValueError("Unexpected release format")
p = m["pieces"]
items = [p["pi-roam"],p["node"]["linux-x64"],p["piEnv"]["linux-x64"]]
for i in items:
    if not re.fullmatch(r"[a-zA-Z0-9._+-]+\.tar\.gz",i["file"]) or not re.fullmatch("[a-f0-9]{64}",i["sha256"]):
        raise ValueError("Invalid archive metadata")
s = pathlib.Path("PKGBUILD.in").read_text().replace("@VERSION@",v+".r"+b)
for key,i in zip(["ROAM","NODE","ENV"],items):
    s = s.replace("@"+key+"@",i["file"]).replace("@"+key+"SUM@",i["sha256"])
pathlib.Path("PKGBUILD").write_text(s.replace("@LICENSE@",hashlib.sha256(pathlib.Path("LICENSE").read_bytes()).hexdigest()))
