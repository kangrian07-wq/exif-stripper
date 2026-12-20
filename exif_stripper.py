#!/usr/bin/env python3
"""Strip EXIF/GPS and text metadata from JPEG and PNG photos, locally.

Phone photos carry GPS coordinates, device model, and timestamps in
EXIF. Before posting a photo publicly, remove that metadata. This tool
rewrites JPEG files without APP1 (EXIF/XMP) and comment segments, and
PNG files without eXIf/tEXt/iTXt/zTXt/time chunks. The image pixels are
copied byte-for-byte; nothing is re-encoded, nothing is uploaded.
Standard library only.
"""
import argparse, struct, sys

JPEG_DROP = {0xE1, 0xFE}  # APP1 (EXIF/XMP), COM (comment)
PNG_DROP = {b"eXIf", b"tEXt", b"iTXt", b"zTXt", b"tIME"}

def strip_jpeg(data):
    if not data.startswith(b"\xff\xd8"):
        raise ValueError("not a JPEG file")
    out = bytearray(b"\xff\xd8")
    i, removed = 2, []
    while i < len(data):
        if data[i] != 0xFF:
            raise ValueError("corrupt JPEG segment")
        marker = data[i + 1]
        if marker == 0xDA:  # SOS: compressed image data follows to EOF
            out += data[i:]
            break
        if marker == 0xD9:  # EOI
            out += data[i:i + 2]
            break
        length = struct.unpack(">H", data[i + 2:i + 4])[0]
        segment = data[i:i + 2 + length]
        if marker in JPEG_DROP:
            removed.append("APP1/EXIF" if marker == 0xE1 else "COM")
        else:
            out += segment
        i += 2 + length
    return bytes(out), removed

def strip_png(data):
    signature = b"\x89PNG\r\n\x1a\n"
    if not data.startswith(signature):
        raise ValueError("not a PNG file")
    out = bytearray(signature)
    i, removed = len(signature), []
    while i < len(data):
        length = struct.unpack(">I", data[i:i + 4])[0]
        chunk_type = data[i + 4:i + 8]
        chunk = data[i:i + 12 + length]
        if chunk_type in PNG_DROP:
            removed.append(chunk_type.decode("ascii"))
        else:
            out += chunk
        i += 12 + length
        if chunk_type == b"IEND":
            break
    return bytes(out), removed

def strip_image(data):
    if data.startswith(b"\xff\xd8"):
        return strip_jpeg(data)
    if data.startswith(b"\x89PNG"):
        return strip_png(data)
    raise ValueError("unsupported format: only JPEG and PNG")

def main(argv=None):
    p = argparse.ArgumentParser(description="Strip EXIF/GPS metadata from JPEG/PNG photos.")
    p.add_argument("input", help="input .jpg/.png photo")
    p.add_argument("-o", "--output", help="output file (default: <name>.clean.<ext>)")
    p.add_argument("--in-place", action="store_true", help="overwrite the input file")
    a = p.parse_args(argv)
    data = open(a.input, "rb").read()
    try:
        cleaned, removed = strip_image(data)
    except ValueError as e:
        print(f"error: {e}", file=sys.stderr)
        return 2
    if a.in_place:
        output = a.input
    elif a.output:
        output = a.output
    else:
        stem, dot, ext = a.input.rpartition(".")
        output = f"{stem}.clean.{ext}" if dot else a.input + ".clean"
    with open(output, "wb") as f:
        f.write(cleaned)
    print(f"{a.input}: removed {', '.join(removed) if removed else 'nothing'} "
          f"({len(data)} -> {len(cleaned)} bytes) -> {output}")
    return 0

if __name__ == "__main__":
    raise SystemExit(main())
