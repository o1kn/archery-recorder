import tempfile
import unittest
from pathlib import Path

from build_all import prune


class PruneTest(unittest.TestCase):
    def test_removes_only_previously_generated_files(self):
        with tempfile.TemporaryDirectory() as tmp:
            base = Path(tmp)
            manifest = base/'.generated'
            for name in ('old.drawio', 'kept.drawio', 'manual.drawio'):
                (base/name).write_text('x')
            manifest.write_text('old.drawio\nkept.drawio\n')
            prune(manifest, {base/'kept.drawio'})
            self.assertFalse((base/'old.drawio').exists())
            self.assertTrue((base/'kept.drawio').exists())
            self.assertTrue((base/'manual.drawio').exists())
            self.assertEqual(manifest.read_text().split(), ['kept.drawio'])


if __name__ == '__main__':
    unittest.main()
