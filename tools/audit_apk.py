import argparse
import json
import struct
import zipfile

PAGE = 16384

def elf_info(data):
    if len(data) < 16 or data[:4] != b'\x7fELF':
        raise ValueError("Invalid ELF")
    cls, endian = data[4:6]
    if cls not in (1, 2) or endian not in (1, 2):
        raise ValueError("Unsupported ELF")
    e = '<' if endian == 1 else '>'
    h = struct.unpack_from(e + ('HHIQQQIHHHHHH' if cls == 2 else 'HHIIIIIHHHHHH'), data, 16)
    machine, phoff, entsize, count = h[1], h[4], h[8], h[9]
    fmt = e + ('IIQQQQQQ' if cls == 2 else 'IIIIIIII')
    if entsize < struct.calcsize(fmt) or phoff + entsize * count > len(data):
        raise ValueError("Invalid program headers")
    loads = []
    for i in range(count):
        p = struct.unpack_from(fmt, data, phoff + i * entsize)
        if p[0] == 1:
            offset, vaddr = (p[2], p[3]) if cls == 2 else (p[1], p[2])
            loads.append({"alignment": p[7], "page_congruent": offset % PAGE == vaddr % PAGE})
    return {"bits": 64 if cls == 2 else 32, "machine": machine,
            "load_segments": loads, "elf_16k": bool(loads) and all(
                p["alignment"] >= PAGE and p["alignment"] & (p["alignment"] - 1) == 0
                and p["page_congruent"] for p in loads)}

def audit(path):
    report = {"libraries": [], "manifest_present": False}
    with zipfile.ZipFile(path) as z, open(path, 'rb') as raw:
        report["manifest_present"] = "AndroidManifest.xml" in z.namelist()
        for entry in z.infolist():
            if not entry.filename.startswith("lib/") or not entry.filename.endswith(".so"):
                continue
            row = {"path": entry.filename, "stored": entry.compress_type == zipfile.ZIP_STORED}
            try:
                raw.seek(entry.header_offset)
                header = raw.read(30)
                if header[:4] != b'PK\x03\x04':
                    raise ValueError("Invalid ZIP header")
                name_len, extra_len = struct.unpack_from('<HH', header, 26)
                offset = entry.header_offset + 30 + name_len + extra_len
                row["zip_16k"] = offset % PAGE == 0 if row["stored"] else None
                row.update(elf_info(z.read(entry)))
            except (ValueError, struct.error, zipfile.BadZipFile, RuntimeError) as exc:
                row["error"] = str(exc)
            report["libraries"].append(row)
    report["arm64_present"] = any(r["path"].startswith("lib/arm64-v8a/") and r.get("machine") == 183 and r.get("bits") == 64 for r in report["libraries"])
    return report

if __name__ == "__main__":
    parser = argparse.ArgumentParser()
    parser.add_argument("apk")
    print(json.dumps(audit(parser.parse_args().apk), indent=2))
