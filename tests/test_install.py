import sys
import unittest
from pathlib import Path
from unittest.mock import patch, call, Mock
sys.path.insert(0,str(Path(__file__).resolve().parents[1]))
import install as app

class Installer(unittest.TestCase):
    def test_logging_override(self):
        import tempfile
        with tempfile.TemporaryDirectory() as folder:
            rule=Path(folder)/"service.d"/"rule.conf"
            with patch.object(app,"LOG_RULE",rule), patch.object(app,"run"), patch.object(app,"read",return_value=str(rule)):
                app.protect_logs()
                app.protect_logs()
                self.assertEqual(rule.read_text(),app.LOG_CONTENT)
                rule.write_text("custom")
                with self.assertRaises(RuntimeError): app.protect_logs()
                self.assertEqual(rule.read_text(),"custom")

    def test_logging_filter(self):
        import subprocess,shutil
        if not shutil.which("sed"): self.skipTest("requires GNU sed")
        expr=app.LOG_CONTENT.split('sed -u -E "')[1].split('"')[0]
        url="rtsp://alpha.example.invalid/demo"
        line=f"Alpha: {url}, H264, decoded in hardware"
        result=subprocess.check_output(["sed","-E",expr],input=line,text=True)
        self.assertEqual(result,"Alpha: [redacted] H264, decoded in hardware")

    def test_checksum(self):
        with self.assertRaises(RuntimeError):
            app.verify(b"wrong archive",app.DEB_HASH["armhf"])

    def test_private_input(self):
        import tempfile,os
        if os.name!="posix": self.skipTest("Linux permissions")
        with tempfile.TemporaryDirectory() as folder:
            path=Path(folder)/"sample"
            path.write_bytes(Path("examples/wall.example.yaml").read_bytes())
            path.chmod(0o600)
            with self.assertRaises(RuntimeError): app.config(path)
            path.write_bytes(b"feeds: rtsp-test displays: example")
            self.assertEqual(app.config(path),path.read_bytes())
            path.chmod(0o644)
            with self.assertRaises(RuntimeError): app.config(path)
            with self.assertRaises(OSError): app.config(Path(folder)/"missing")

    def test_preflight(self):
        with patch.object(sys,"argv",["install.py","--config","test","--dry-run"]), patch.object(app,"config",return_value=b"fake"), patch.object(app,"system_check",return_value=("armhf",None)), patch.object(app,"TARGET") as target, patch.object(app.subprocess,"run",return_value=Mock(stdout="")), patch.object(app,"fetch") as fetch,patch.object(app,"deploy") as deploy,patch.dict(app.os.environ):
            target.exists.return_value=False
            app.main()
            fetch.assert_not_called()
            deploy.assert_not_called()

    def test_startup_and_restore(self):
        for success in (True,False):
            with patch.object(app,"TARGET") as target,patch.object(app,"DEFAULT") as default, \
                 patch.object(app,"stage") as stage,patch.object(app,"ready",side_effect=[False,success]), \
                 patch.object(app,"read",return_value="234"),patch.object(app,"run") as run, \
                 patch.object(app.subprocess,"run",return_value=Mock(returncode=0)),patch.object(app.time,"sleep"):
                target.is_symlink.return_value=target.parent.is_symlink.return_value=False
                target.read_bytes.return_value=default.read_bytes.return_value=b"previous"
                if success:
                    self.assertEqual(app.deploy(b"new"),"234")
                    stage.assert_called_once_with(b"new")
                else:
                    with self.assertRaises(RuntimeError): app.deploy(b"new")
                    self.assertEqual(stage.call_args_list,[call(b"new"),call(b"previous")])
                    run.assert_called_with("systemctl","stop",app.SERVICE)
                target.read_bytes.return_value=b"custom"
                with self.assertRaises(RuntimeError): app.deploy(b"new")
