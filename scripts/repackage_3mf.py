import os, sys, zipfile, time

# usage: python -I repackage_3mf.py <src_dir> <out_3mf>
# Re-packages a 3MF (OPC) tree: [Content_Types].xml first, forward-slash
# relative paths, everything else under the source tree included verbatim.
SRC = os.path.abspath(sys.argv[1])
OUT = os.path.abspath(sys.argv[2])

# Build-artifact files that must never land inside the package.
EXCLUDE = {"obj6_cap.model"}

files = []
for root, _dirs, names in os.walk(SRC):
    for n in names:
        if n in EXCLUDE:
            continue
        full = os.path.join(root, n)
        rel = os.path.relpath(full, SRC).replace(os.sep, "/")
        files.append((rel, full))

rels = sorted(f[0] for f in files if f[0] != "[Content_Types].xml")
ordered = ["[Content_Types].xml"] + rels

os.makedirs(os.path.dirname(OUT), exist_ok=True)
with zipfile.ZipFile(OUT, "w", zipfile.ZIP_DEFLATED) as z:
    for rel in ordered:
        full = next(f[1] for f in files if f[0] == rel)
        st = os.stat(full)
        zi = zipfile.ZipInfo(rel)
        zi.date_time = time.localtime(st.st_mtime)[:6]
        zi.external_attr = (st.st_mode & 0xFFFF) << 16
        with open(full, "rb") as fh:
            z.writestr(zi, fh.read())

print("wrote", OUT, "with", len(ordered), "parts")
for rel in ordered:
    print("  ", rel)
