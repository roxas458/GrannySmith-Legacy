"""Inventory game method references without distributing decompiled code."""
import argparse
import struct
import zipfile

def inspect(data):
    if not data.startswith(b"dex\n"):
        raise ValueError("Not a standard DEX file")
    def u(offset):
        return struct.unpack_from("<I", data, offset)[0]
    strings = []
    for i in range(u(56)):
        k = u(u(60) + 4*i)
        for _ in range(5):
            b = data[k]
            k += 1
            if not b & 128:
                break
        else:
            raise ValueError("Invalid string length")
        strings.append(data[k:data.index(0,k)].decode("utf-8","replace"))
    types = [strings[u(u(68)+4*i)] for i in range(u(64))]
    for i in range(u(88)):
        cls, proto, name = struct.unpack_from("<HHI", data, u(92)+8*i)
        owner = types[cls]
        if owner.startswith(("Lcom/mediocre/", "Lcom/d/")):
            yield owner, strings[name], proto

def main():
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("apk")
    args = p.parse_args()
    with zipfile.ZipFile(args.apk) as z:
        for name in z.namelist():
            if name.startswith("classes") and name.endswith(".dex"):
                for owner, method, proto in inspect(z.read(name)):
                    print(name, owner, method, proto, sep="\t")

if __name__ == "__main__":
    main()
