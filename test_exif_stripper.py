import struct, unittest
from exif_stripper import strip_jpeg, strip_png, strip_image

def jpeg_segment(marker, payload):
    return b"\xff" + bytes([marker]) + struct.pack(">H", len(payload) + 2) + payload

def png_chunk(kind, payload):
    import zlib
    return (struct.pack(">I", len(payload)) + kind + payload
            + struct.pack(">I", zlib.crc32(kind + payload) & 0xFFFFFFFF))

class TestStrip(unittest.TestCase):
    def test_jpeg_removes_exif_keeps_image(self):
        exif = jpeg_segment(0xE1, b"Exif\x00\x00GPS-DATA-HERE")
        app0 = jpeg_segment(0xE0, b"JFIF\x00")
        sos_and_data = b"\xff\xda" + b"\x00\x08scan-data\xff\xd9"
        data = b"\xff\xd8" + app0 + exif + sos_and_data
        cleaned, removed = strip_jpeg(data)
        self.assertEqual(removed, ["APP1/EXIF"])
        self.assertNotIn(b"GPS-DATA-HERE", cleaned)
        self.assertIn(b"JFIF", cleaned)
        self.assertIn(b"scan-data", cleaned)
    def test_png_removes_text_and_exif_chunks(self):
        ihdr = png_chunk(b"IHDR", b"\x00" * 13)
        text = png_chunk(b"tEXt", b"Author\x00Someone")
        exif = png_chunk(b"eXIf", b"II*\x00gps")
        iend = png_chunk(b"IEND", b"")
        data = b"\x89PNG\r\n\x1a\n" + ihdr + text + exif + iend
        cleaned, removed = strip_png(data)
        self.assertEqual(removed, ["tEXt", "eXIf"])
        self.assertNotIn(b"Someone", cleaned)
        self.assertIn(b"IHDR", cleaned)
    def test_rejects_other_formats(self):
        with self.assertRaises(ValueError):
            strip_image(b"GIF89a....")

if __name__ == "__main__":
    unittest.main()
