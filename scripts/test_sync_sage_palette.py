import io
from pathlib import Path
import sys
from tempfile import TemporaryDirectory
import unittest
from unittest.mock import patch
from urllib.error import HTTPError

import sync_sage_palette as sync


class HeadlandSyncTests(unittest.TestCase):
    def test_invalid_remote_inputs_leave_outputs_untouched(self):
        for status in ("modified", "unavailable"):
            with self.subTest(status=status), TemporaryDirectory() as directory:
                root = Path(directory)
                url = "https://raw.githubusercontent.com/lanej/headland/034e858bb0bf8deaa9e5a1308bf74e2589d317de/design-system/generated/colors.json"

                def fetch(request_url, *, timeout):
                    self.assertEqual(request_url, url)
                    if status == "unavailable":
                        raise HTTPError(url, 404, "Not found", {}, None)
                    return io.BytesIO(b"modified upstream content")

                with patch.multiple(sync, ROOT=root), patch.object(sys, "argv", [sync.__file__]), patch("urllib.request.urlopen", fetch):
                    if status == "unavailable":
                        with self.assertRaises(HTTPError):
                            sync.main()
                    else:
                        with self.assertRaisesRegex(ValueError, "unexpected Headland input"):
                            sync.main()
                self.assertEqual(list(root.iterdir()), [])


if __name__ == "__main__":
    unittest.main()
