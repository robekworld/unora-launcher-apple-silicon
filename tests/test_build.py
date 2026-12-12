import importlib.util
import io
from pathlib import Path
import tarfile
import tempfile
import unittest
import zipfile

spec = importlib.util.spec_from_file_location("build", Path(__file__).resolve().parents[1] / "scripts/build.py")
build = importlib.util.module_from_spec(spec)
spec.loader.exec_module(build)


class InputTests(unittest.TestCase):
    def test_rejects_wrong_archive(self):
        with tempfile.TemporaryDirectory() as temporary:
            path = Path(temporary) / "archive.zip"
            path.write_bytes(b"wrong release")
            with self.assertRaisesRegex(ValueError, "SHA-256 mismatch"):
                build.verify_input(path, build.CONFIG["sha256"])

    def test_rejects_archive_traversal_and_symlinks(self):
        for name, mode in [("../outside", 0), ("/outside", 0), ("link", 0o120777)]:
            with self.subTest(name=name), tempfile.TemporaryDirectory() as temporary:
                path = Path(temporary) / "archive.zip"
                with zipfile.ZipFile(path, "w") as archive:
                    info = zipfile.ZipInfo(name)
                    info.external_attr = mode << 16
                    archive.writestr(info, "outside")
                with self.assertRaisesRegex(ValueError, "Unsafe ZIP"):
                    build.extract_zip(path, Path(temporary) / "extracted")

    def test_runtime_hash_matches_microsoft_sha512(self):
        with tempfile.TemporaryDirectory() as temporary:
            path = Path(temporary) / "runtime.tar.gz"
            path.write_bytes(b"wrong runtime")
            with self.assertRaisesRegex(ValueError, "SHA-512 mismatch"):
                build.verify_input(path, build.CONFIG["runtime_sha512"], "sha512")

    def test_runtime_extraction_preserves_host_permissions(self):
        with tempfile.TemporaryDirectory() as temporary:
            root = Path(temporary)
            archive = root / "runtime.tar.gz"
            with tarfile.open(archive, "w:gz") as output:
                for name, mode in [("./dotnet", 0o755), ("shared/core.dll", 0o644)]:
                    entry = tarfile.TarInfo(name)
                    entry.mode = mode
                    entry.size = 7
                    output.addfile(entry, io.BytesIO(b"fixture"))
            build.extract_runtime(archive, root / "extracted")
            self.assertEqual((root / "extracted/dotnet").stat().st_mode & 0o777, 0o755)
            self.assertEqual((root / "extracted/shared/core.dll").read_bytes(), b"fixture")

    def test_runtime_rejects_unsafe_members_before_writing(self):
        for name, kind in [("../outside", tarfile.REGTYPE), ("/outside", tarfile.REGTYPE),
                           ("link", tarfile.SYMTYPE), ("hardlink", tarfile.LNKTYPE),
                           ("device", tarfile.CHRTYPE)]:
            with self.subTest(name=name), tempfile.TemporaryDirectory() as temporary:
                root = Path(temporary)
                archive = root / "runtime.tar.gz"
                with tarfile.open(archive, "w:gz") as output:
                    output.addfile(tarfile.TarInfo("safe"), io.BytesIO())
                    entry = tarfile.TarInfo(name)
                    entry.type = kind
                    entry.linkname = "outside"
                    output.addfile(entry)
                with self.assertRaisesRegex(ValueError, "Unsafe runtime"):
                    build.extract_runtime(archive, root / "extracted")
                self.assertFalse((root / "extracted").exists())


if __name__ == "__main__":
    unittest.main()
