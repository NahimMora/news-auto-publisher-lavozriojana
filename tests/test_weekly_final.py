from unittest import TestCase
from unittest.mock import Mock
from datetime import date
from tempfile import TemporaryDirectory
from utils.weekly_export import archive,read_week,reconcile_push,weekly,media_kit


class FinalWeekly(TestCase):
    def test_archive(self):
        with TemporaryDirectory() as root:
            row=weekly(date(2026,12,7),{})
            target=archive(row,root)
            self.assertEqual(target,archive(row,root))
            row["windows"][0]["current"]["ig_net"]=-2
            with self.assertRaises(FileExistsError):
                archive(row,root)
            self.assertNotEqual(target,archive(row,root,revision=2))
            self.assertIsNone(media_kit(date(2026,12,7),{})["geography"])

    def test_remote(self):
        sha="a"*40
        self.assertEqual(reconcile_push(sha,Mock(side_effect=[None,sha]),Mock(side_effect=TimeoutError())),"confirmed")
        self.assertEqual(reconcile_push(sha,Mock(side_effect=[None,"b"*40]),Mock()),"conflict")
        send=Mock()
        reconcile_push(sha,lambda:sha,send)
        send.assert_not_called()

    def test_c3(self):
        row=dict(contract="C3.2",unit="rows",interval="[from,to)",coverage="unknown",
            denominator="observed_rows",missing=dict(sessions="unavailable",waClicks="unavailable"),source="PageView",method="rows_v1",zone="America/Argentina/La_Rioja",v=1,
            quality="partial",eligible=None,observed=None,sessions=None,waClicks=None,rows=[],reason=None,
            generatedAt="2026-01-05T13:00:00Z",views=11,to="2026-01-05T00:00:00-03:00")
        row["from"]="2025-12-29T00:00:00-03:00"
        response=Mock(status_code=200,content=b"mock")
        response.json.return_value=dict(ok=True,data=row)
        def run():
            return read_week(date(2026,1,5),"https://example.org","x"*32,request=Mock(return_value=response))
        self.assertEqual(run()["views"],11)
        row["private"]={"email":"mock"}
        with self.assertRaises(ValueError):
            run()
        response.status_code=429
        with self.assertRaises(TimeoutError):
            run()
