# exif-stripper

Strip EXIF/GPS and text metadata from JPEG and PNG photos **locally**,
before you post them. Pure standard library — pixels are copied
byte-for-byte, never re-encoded, nothing is uploaded anywhere.

Phone photos quietly carry GPS coordinates, device model, and timestamps.
Online "EXIF remover" sites ask you to upload the very photo you are trying
to make private. This does it on your own machine in one command.

## Try it in 1 minute

```bash
git clone https://github.com/kangrian07-wq/exif-stripper
cd exif-stripper
python3 exif_stripper.py photo.jpg
```

```text
photo.jpg: removed APP1/EXIF (2841132 -> 2839904 bytes) -> photo.clean.jpg
```

## What is removed

- **JPEG**: APP1 segments (EXIF incl. GPS, and XMP) and comment segments
- **PNG**: `eXIf`, `tEXt`, `iTXt`, `zTXt`, and `tIME` chunks

## Options

- `-o out.jpg` — choose the output name
- `--in-place` — overwrite the original (default keeps it untouched)

## Tests

```bash
python3 -m unittest -v
```

## License

MIT
