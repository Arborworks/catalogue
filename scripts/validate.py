"""Validate catalogue.json: format always; with --download, also fetch each jar and check sha256 and mod id."""
import hashlib, io, json, re, sys, urllib.request, zipfile

FIELDS = ["id", "name", "description", "version", "url", "sha256", "requires_arbor", "game_version", "source"]


def problems(entries, download=False):
    out = []
    if not isinstance(entries, list):
        return ["catalogue.json must be a JSON array"]
    seen = set()
    for i, e in enumerate(entries):
        where = f"entry {i}"
        if not isinstance(e, dict):
            out.append(f"{where}: not an object")
            continue
        where = f"entry {i} ({e.get('id', '?')})"
        for f in FIELDS:
            if not isinstance(e.get(f), str) or not e.get(f).strip():
                out.append(f"{where}: missing or empty {f}")
        extra = set(e) - set(FIELDS)
        if extra:
            out.append(f"{where}: unknown field(s) {sorted(extra)}")
        if not re.fullmatch(r"[a-z0-9][a-z0-9_-]*", str(e.get("id", ""))):
            out.append(f"{where}: bad id")
        if isinstance(e.get("id"), str):  # a list or object is unhashable, and is already reported above
            if e["id"] in seen:
                out.append(f"{where}: duplicate id")
            seen.add(e["id"])
        if not re.fullmatch(r"\d+\.\d+\.\d+", str(e.get("version", ""))):
            out.append(f"{where}: version must be X.Y.Z")
        if not str(e.get("url", "")).startswith("https://") or any(c in str(e.get("url")) for c in ",| "):
            out.append(f"{where}: url must be https:// without , | or spaces")
        if not re.fullmatch(r"[0-9a-f]{64}", str(e.get("sha256", ""))):
            out.append(f"{where}: sha256 must be 64 lowercase hex digits")
        if not re.fullmatch(r">=\d+\.\d+\.\d+", str(e.get("requires_arbor", ""))):
            out.append(f"{where}: requires_arbor must look like >=X.Y.Z")
        if download and not any(p.startswith(where) for p in out):
            try:
                data = urllib.request.urlopen(e["url"], timeout=60).read()
            except Exception as exc:  # noqa: BLE001
                out.append(f"{where}: download failed: {exc}")
                continue
            if hashlib.sha256(data).hexdigest() != e["sha256"]:
                out.append(f"{where}: sha256 does not match the jar at url")
            try:
                props = zipfile.ZipFile(io.BytesIO(data)).read("arbor-mod.properties").decode()
                ids = re.findall(r"(?m)^\s*id\s*=\s*(\S+)", props)
                if ids != [e["id"]]:
                    out.append(f"{where}: arbor-mod.properties id is {ids}, not {e['id']}")
            except KeyError:
                out.append(f"{where}: the jar has no arbor-mod.properties")
            except Exception as exc:  # noqa: BLE001
                out.append(f"{where}: cannot read arbor-mod.properties from the file at url: {exc}")
    return out


def main(argv):
    download = "--download" in argv
    entries = json.load(open("catalogue.json"))
    found = problems(entries, download)
    for p in found:
        print("catalogue:", p)
    print(f"catalogue: {len(entries)} entr{'y' if len(entries) == 1 else 'ies'}, {'OK' if not found else 'FAIL'}")
    return 1 if found else 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
