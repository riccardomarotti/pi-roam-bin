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
if items[0]["file"] != f"pi-roam-{b}.tar.gz":
    raise ValueError("Unexpected Pi Roam build filename")

def version_tuple(version):
    return tuple(map(int, version.split(".")))

def package_version(version, build, previous):
    if not previous.exists():
        return version, 1
    old = previous.read_text()
    old_version, legacy = re.search(r"^pkgver=(\d+\.\d+\.\d+)(?:\.r(\d{12}))?$", old, re.M).groups()
    old_build = re.search(r"^_roam=pi-roam-(\d{12})\.tar\.gz$", old, re.M)[1]
    old_rel = int(re.search(r"^pkgrel=(\d+)$", old, re.M)[1])
    if version_tuple(version) > version_tuple(old_version):
        return version, 1
    if version != old_version or build < old_build:
        raise ValueError("Refusing upstream downgrade")
    if legacy:
        # Keep the existing pkgver until the next upstream version.
        version += ".r" + legacy
    return version, old_rel + int(build > old_build)

version, release = package_version(v, b, pathlib.Path("aur/PKGBUILD"))
s = pathlib.Path("PKGBUILD.in").read_text().replace("@VERSION@", version)
s = s.replace("@RELEASE@", str(release))
for key,i in zip(["ROAM","NODE","ENV"],items):
    s = s.replace("@"+key+"@",i["file"]).replace("@"+key+"SUM@",i["sha256"])
pathlib.Path("PKGBUILD").write_text(s.replace("@LICENSE@",hashlib.sha256(pathlib.Path("LICENSE").read_bytes()).hexdigest()))
