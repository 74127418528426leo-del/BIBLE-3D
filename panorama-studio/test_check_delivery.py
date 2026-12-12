"""Small fixtures for the handoff failures encountered in the Good Shepherd post."""
import hashlib
from pathlib import Path
from tempfile import TemporaryDirectory
import unittest
import zipfile

from check_delivery import check_caption, check_zip


class DeliveryTests(unittest.TestCase):
    def test_default_caption(self):
        text = "Swipe through the scene. Luke 15:5 KJV #One #Two #Three #Four #Five"
        self.assertEqual(len(check_caption(text)), 5)
        for t in (text.split("#")[0], text + " #Six", text.replace("Five", "one"),
                  text.replace("Swipe", "Walk"), text.replace("15:5", "")):
            with self.assertRaises(ValueError):
                check_caption(t)

    def test_mixed_revisions_and_missing_files(self):
        frames = [(f"{i:02}.png", bytes([i % 8])) for i in range(1, 10)]
        records = [{"file": n, "sha256": hashlib.sha256(b).hexdigest()} for n, b in frames]
        with TemporaryDirectory() as tmp:
            archive = Path(tmp) / "test.zip"

            def write(version):
                with zipfile.ZipFile(archive, "w") as zf:
                    for name, data in version:
                        zf.writestr(name, data)

            write(frames)
            self.assertEqual(check_zip(archive, records), hashlib.sha256(archive.read_bytes()).hexdigest())
            for invalid in (frames[:4], list(reversed(frames)), frames[:5] + [("06.png", b"old")] + frames[6:]):
                write(invalid)
                with self.assertRaises(ValueError):
                    check_zip(archive, records)


if __name__ == "__main__":
    unittest.main()
