"""Offline checks for fresh installs, partial failures and the media boundary."""
import json
from concurrent.futures import ThreadPoolExecutor
import threading
import shutil
import subprocess as sp
import sys
import tempfile
import unittest
from pathlib import Path
from unittest.mock import patch
from zipfile import ZipFile

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "scripts"))
import dispatch as d
import demo
import blind_review as av
import package_release as pack


class Team(unittest.TestCase):
    def test_keep_other_result_on_quota_failure(self):
        gate = threading.Barrier(2)
        cmd = [sys.executable,"-B",str(Path(demo.__file__).resolve()),"dsh"]
        with patch.object(d,"emit") as log, \
             patch.object(d,"check_agy",side_effect=d.Stop("quota")), \
             patch.object(d,"route",return_value=["offline","sample"]), \
             patch.object(d,"check_dsh",return_value=(cmd,None)), \
             ThreadPoolExecutor(2) as pool:
            first=pool.submit(d.run,d.AGY,"test",10,gate)
            other=pool.submit(d.run,d.DSH,"sum > 8 in 4,11,19,8",10,gate)
            self.assertFalse(first.result())
            self.assertTrue(other.result())
            self.assertTrue(any(c.args==(d.AGY,"alert") and c.kwargs["code"]=="quota"
                                for c in log.call_args_list))
            log.assert_any_call(d.DSH,"received",answer="30")

    def test_duplicate(self):
        with self.assertRaises(ValueError):
            d.unique_jobs([("dsh","one"),("dsh","two")])

    def test_config(self):
        with tempfile.TemporaryDirectory() as tmp:
            path = Path(tmp)/"settings.local.json"
            with patch.object(d, "CONFIG", path):
                with self.assertRaisesRegex(d.Stop, "set_dsh_route"):
                    d.route()
                for value in ({"api_key":"placeholder"}, {"agy_exe":12}, {"dsh_launcher":"relative.cmd"}):
                    path.write_text(json.dumps(value))
                    with self.assertRaisesRegex(d.Stop, "invalid_settings"):
                        d.settings()

    def test_credential_free_distribution(self):
        with tempfile.TemporaryDirectory() as tmp:
            dest = Path(tmp)/"team.zip"
            pack.package(ROOT, dest)
            with ZipFile(dest) as archive:
                self.assertTrue(all(n.startswith("dagua-agent-team/") for n in archive.namelist()))
                for name in archive.namelist():
                    self.assertNotIn("settings.local", name)
                    self.assertNotIn("/work/", name)
            with self.assertRaises(FileExistsError):
                pack.package(ROOT, dest)

    def test_rate_limits(self):
        for message in ("积分为0","没有积分","insufficient_quota","zero credits remaining"):
            self.assertEqual(d.classify(message),"quota")
        self.assertEqual(d.classify("HTTP 429"),"rate_limit")

    def test_unauthorized_tool(self):
        event = {"event":"step_update","step_update":{"step_type":"tool"}}
        with patch.object(d,"emit"), self.assertRaisesRegex(d.Stop,"unexpected_tool"):
            from unittest.mock import MagicMock
            d.agy(MagicMock(), lambda:event, MagicMock(), "demo", ROOT)

    def test_media_evidence(self):
        segments = [{"file":"part00.mp4","seconds":15}]
        read = dict(file="part00.mp4",layers=["frames","audio"],start_ms=0,end_ms=15000)
        report = "[part00.mp4|AV] blue, chime"
        with patch.object(d, "emit"):
            av.coverage(segments,False,[read],report)
            for variant in (dict(read,end_ms=200),dict(read,layers=["frames"])):
                with self.assertRaisesRegex(d.Stop,"review_incomplete"):
                    av.coverage(segments,False,[variant],report)

    def test_no_abbreviated_upload_authorization(self):
        with patch.object(sys, "argv", ["blind_review.py","clip.mp4","--output",".","--a"]), \
             patch.object(sys,"stderr"), patch.object(av,"submit") as submit, \
             self.assertRaises(SystemExit) as error:
            av.main()
        self.assertEqual(error.exception.code, 2)
        submit.assert_not_called()

    def test_quota_before_submit(self):
        for value, code in (({}, "quota_unverified"),({"weekly":0},"quota")):
            with patch.object(d,"check_agy",return_value=(["dummy"],{})), \
                 patch.object(av,"snapshot",return_value=value), patch.object(av,"review") as review:
                with self.assertRaisesRegex(d.Stop,code):
                    av.submit(ROOT,[],False,60,0)
                review.assert_not_called()

    @unittest.skipUnless(shutil.which("ffmpeg") and shutil.which("ffprobe"),"FFmpeg required")
    def test_visual_only_and_packets(self):
        with tempfile.TemporaryDirectory() as tmp:
            root=Path(tmp)
            clip=root/"media test.mp4"
            sp.run(["ffmpeg","-nostdin","-v","error","-f","lavfi","-i","color=blue:s=160x120:r=10",
                    "-f","lavfi","-i","anullsrc=r=48000:cl=stereo","-t","30","-c:v","libx264",
                    "-c:a","aac",clip],check=True)
            for visual in (True,False):
                run=root/str(visual)
                run.mkdir()
                clips=av.prepare(clip,run,visual)
                self.assertEqual(len(clips),2)
                self.assertEqual(sum(c["frames"] for c in clips),300)
                for c in clips:
                    _, audio=av.inspect(run/"media"/c["file"])
                    self.assertEqual(audio is None,visual)


if __name__=="__main__":
    unittest.main()
