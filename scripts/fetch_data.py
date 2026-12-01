"""Fetch the MBPP temperature 0.3 test samples from the mbr-exec release with HTTP range reads, plus MBPP itself.

Only the needed members are read; the 2.2 GB archive never lands on disk. Writes a sha256 manifest next to the files.
"""
import hashlib
import io
import json
import os
import sys
import urllib.request
import zipfile

RELEASE = "https://dl.fbaipublicfiles.com/mbr-exec/mbr-exec-release.zip"
MBPP_COMMIT = sys.argv[2] if len(sys.argv) > 2 else "master"
MBPP_URL = f"https://raw.githubusercontent.com/google-research/google-research/{MBPP_COMMIT}/mbpp/mbpp.jsonl"
SUFFIXES = (".jsonl", ".exec.pkl", ".execfullpass.pkl")


class HttpRange(io.RawIOBase):
    def __init__(self, url):
        self.url, self.pos = url, 0
        with urllib.request.urlopen(urllib.request.Request(url, method="HEAD")) as r:
            self.size = int(r.headers["Content-Length"])

    def seekable(self):
        return True

    def readable(self):
        return True

    def tell(self):
        return self.pos

    def seek(self, off, whence=0):
        self.pos = {0: off, 1: self.pos + off, 2: self.size + off}[whence]
        return self.pos

    def readinto(self, b):
        if not len(b) or self.pos >= self.size:
            return 0
        end = min(self.pos + len(b), self.size) - 1
        req = urllib.request.Request(self.url, headers={"Range": f"bytes={self.pos}-{end}"})
        with urllib.request.urlopen(req) as r:
            d = r.read()
        b[:len(d)] = d
        self.pos += len(d)
        return len(d)


def main(out):
    os.makedirs(out, exist_ok=True)
    z = zipfile.ZipFile(io.BufferedReader(HttpRange(RELEASE), buffer_size=1 << 20))
    wanted = [i for i in z.infolist() if "/mbpp/seed-" in i.filename and "/sample-0.3/" in i.filename
              and (os.path.basename(i.filename) == "configs.pkl"
                  or (os.path.basename(i.filename).startswith("test-") and i.filename.endswith(SUFFIXES)))]
    manifest = {}
    for info in wanted:
        rel = info.filename.split("/mbpp/", 1)[1]
        dest = os.path.join(out, "release", rel)
        if not os.path.exists(dest):
            os.makedirs(os.path.dirname(dest), exist_ok=True)
            with z.open(info) as src, open(dest + ".part", "wb") as dst:
                dst.write(src.read())
            os.replace(dest + ".part", dest)
        manifest[f"release/{rel}"] = hashlib.sha256(open(dest, "rb").read()).hexdigest()
    mbpp = os.path.join(out, "mbpp.jsonl")
    if not os.path.exists(mbpp):
        with urllib.request.urlopen(MBPP_URL) as r, open(mbpp, "wb") as f:
            f.write(r.read())
    manifest["mbpp.jsonl"] = hashlib.sha256(open(mbpp, "rb").read()).hexdigest()
    with open(os.path.join(out, "MANIFEST.json"), "w") as f:
        json.dump({"release_url": RELEASE, "mbpp_url": MBPP_URL, "files": manifest}, f, indent=1, sort_keys=True)
    print(f"{len(wanted)} release members, mbpp.jsonl, manifest written to {out}")


if __name__ == "__main__":
    main(sys.argv[1])
