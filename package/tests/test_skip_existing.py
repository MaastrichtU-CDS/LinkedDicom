"""CLI traversal tests using empty, synthetic DICOM placeholders."""

from pathlib import Path
from unittest import TestCase
from unittest.mock import patch

from click.testing import CliRunner

from LinkedDicom import LinkedDicom
from LinkedDicom.cli import main_parse


class SkipExistingTests(TestCase):
    def test_completed_root_is_not_overwritten(self):
        runner = CliRunner()
        with runner.isolated_filesystem():
            output = Path("linkeddicom.ttl")
            output.write_text("# existing")
            with patch.object(LinkedDicom, "LinkedDicom") as constructor:
                result = runner.invoke(main_parse, ["--skip-existing", "."])
            self.assertEqual(result.exit_code, 0, result.output)
            constructor.assert_not_called()
            self.assertEqual(output.read_text(), "# existing")

    def test_only_completed_subtrees_are_pruned(self):
        runner = CliRunner()
        with runner.isolated_filesystem():
            Path("done/nested").mkdir(parents=True)
            Path("done/linkeddicom.ttl").write_text("# existing")
            Path("other.ttl").write_text("# unrelated")
            Path("retry").mkdir()
            Path("retry/linkeddicom.ttl").touch()
            files = ["done/a.dcm", "done/nested/b.dcm", "c.DCM", "retry/d.dcm"]
            for name in files:
                Path(name).touch()

            cls = LinkedDicom.LinkedDicom
            with patch.object(cls, "__init__", return_value=None), \
                    patch.object(cls, "parseDcmFile") as parse, \
                    patch.object(cls, "saveResults"):
                for options, expected in [(["--skip-existing"], files[2:]), ([], files)]:
                    parse.reset_mock()
                    result = runner.invoke(main_parse, options + ["."])
                    self.assertEqual(result.exit_code, 0, result.output)
                    self.assertCountEqual(
                        [Path(call.args[0]) for call in parse.call_args_list],
                        [Path(name) for name in expected],
                    )
