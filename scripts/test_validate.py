import hashlib, io, unittest, zipfile
from unittest import mock
from validate import problems

GOOD = {"id": "homes", "name": "Homes", "description": "Homes.", "version": "0.1.0",
        "url": "https://example.com/homes.jar", "sha256": "ab" * 32, "requires_arbor": ">=0.3.0",
        "game_version": "26.3", "source": "https://github.com/Arborworks/homes"}


def jar(props=b"id=homes\n", name="arbor-mod.properties"):
    buf = io.BytesIO()
    with zipfile.ZipFile(buf, "w") as z:
        z.writestr(name, props)
    return buf.getvalue()


def download(*bodies, **change):
    """Problems for one entry per body (ids homes, homes1, ...), each download returning that body."""
    entries = [{**GOOD, "id": f"homes{i or ''}", "sha256": hashlib.sha256(b).hexdigest(), **change}
               for i, b in enumerate(bodies)]
    with mock.patch("urllib.request.urlopen", side_effect=[io.BytesIO(b) for b in bodies]):
        return problems(entries, download=True)


class T(unittest.TestCase):
    def test_good(self):
        self.assertEqual(problems([GOOD]), [])

    def test_empty(self):
        self.assertEqual(problems([]), [])

    def test_bad(self):
        for change in [{"id": "Bad Id"}, {"sha256": "AB" * 32}, {"url": "http://x/a.jar"}, {"url": "https://x/a|b.jar"},
                       {"version": "1.0"}, {"requires_arbor": "0.3"}, {"extra": "x"}, {"name": ""}]:
            self.assertTrue(problems([{**GOOD, **change}]), change)

    def test_duplicate(self):
        self.assertTrue(problems([GOOD, GOOD]))

    def test_not_array(self):
        self.assertTrue(problems({}))

    def test_unhashable_id(self):
        for bad in (["homes"], {"a": "b"}):
            self.assertIn("missing or empty id", problems([{**GOOD, "id": bad}])[0])

    def test_download_good(self):
        self.assertEqual(download(jar()), [])

    def test_download_sha256_mismatch(self):
        found = download(jar(), sha256="ab" * 32)
        self.assertEqual(found, ["entry 0 (homes): sha256 does not match the jar at url"])

    def test_download_wrong_id(self):
        found = download(jar(b"id=other\n"))
        self.assertEqual(found, ["entry 0 (homes): arbor-mod.properties id is ['other'], not homes"])

    def test_download_no_properties(self):
        found = download(jar(name="other.txt"))
        self.assertEqual(found, ["entry 0 (homes): the jar has no arbor-mod.properties"])

    def test_download_unreadable_jar(self):
        for body in (b"<html>not a jar</html>", jar(b"id=\xff\n")):
            found = download(body, jar(b"id=other\n"))
            self.assertEqual(len(found), 2, found)
            self.assertIn("entry 0 (homes): cannot read arbor-mod.properties", found[0])
            self.assertIn("entry 1 (homes1): arbor-mod.properties id is", found[1])  # later entries still checked

    def test_download_failed(self):
        with mock.patch("urllib.request.urlopen", side_effect=OSError("no route")):
            self.assertEqual(problems([GOOD], download=True), ["entry 0 (homes): download failed: no route"])


if __name__ == "__main__":
    unittest.main()
