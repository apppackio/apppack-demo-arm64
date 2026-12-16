import os
import platform
from unittest import TestCase, mock

import archinfo
from app import app


class ArchTestCase(TestCase):
    def test_expected_arch(self):
        """Fails when EXPECTED_ARCH is set and doesn't match this machine."""
        archinfo.check_expected_arch()

    def test_aliases(self):
        for expected, ok in [("arm64", "aarch64"), ("amd64", "x86_64"), ("x86_64", "x86_64")]:
            with mock.patch.dict(os.environ, {"EXPECTED_ARCH": expected}):
                with mock.patch("platform.machine", return_value=ok):
                    archinfo.check_expected_arch()

    def test_mismatch_fails(self):
        with mock.patch.dict(os.environ, {"EXPECTED_ARCH": "arm64"}):
            with mock.patch("platform.machine", return_value="x86_64"):
                with self.assertRaises(RuntimeError):
                    archinfo.check_expected_arch()

    def test_unset_skips_assertion(self):
        with mock.patch.dict(os.environ, clear=True):
            with mock.patch("platform.machine", return_value="anything"):
                archinfo.check_expected_arch()

    def test_native_imports(self):
        info = archinfo.info()
        self.assertGreater(int(info["libpq"]), 0)
        self.assertEqual(info["numpy_check"], "45")


class ViewTestCase(TestCase):
    def setUp(self):
        self.client = app.test_client()

    def test_index(self):
        resp = self.client.get("/")
        self.assertEqual(resp.status_code, 200)
        self.assertIn(platform.machine(), resp.get_data(as_text=True))

    def test_arch_json(self):
        resp = self.client.get("/arch")
        self.assertEqual(resp.status_code, 200)
        self.assertEqual(resp.get_json()["machine"], platform.machine())
        self.assertIn("psycopg", resp.get_json())
