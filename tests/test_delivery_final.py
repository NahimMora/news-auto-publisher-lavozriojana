"""Fallas controladas locales sin proveedores."""
from pathlib import Path
from unittest import TestCase
from unittest.mock import patch,Mock
from tempfile import TemporaryDirectory
from types import SimpleNamespace
import os
from utils import format_reels as fr, file_manager as fm
from scraping.runner import _store_candidate


def _process_transfer(folder, point):
    """Proceso hijo de prueba. Cortar sin ejecutar finally tras la escritura elegida."""
    import time
    queue, hist = str(Path(folder)/"q"), str(Path(folder)/"h")
    article = {"url":"https://example.org/demo", "titulo":"Original"}
    if point == "consume":
        deadline = time.monotonic() + 12
        while not Path(queue).exists():
            if time.monotonic() > deadline:
                raise RuntimeError("Cola ausente")
            time.sleep(0.02)
        def consume(rows):
            if rows != [article]:
                raise AssertionError("Entrega duplicada o ausente")
            return []
        fm.update_json(queue, consume, [], expected_type=list)
        return
    save = fm._save_json_unlocked
    def interrupt(path, value):
        save(path, value)
        if (point == "intent" and path == queue+".transfer.json" and value or
                point == "queue" and path == queue or point == "history" and path == hist):
            os._exit(71)
    with patch.object(fm, "_save_json_unlocked", side_effect=interrupt):
        _store_candidate(queue, hist, article)


class Transfer(TestCase):
    @patch.dict(os.environ, SCRAPE_TRANSFER_GUARD="true", JSON_LOCK_STALE_SECONDS="0.01")
    def test_physical_cuts(self):
        import multiprocessing
        import time
        spawn = multiprocessing.get_context("spawn")
        article = {"url":"https://example.org/demo", "titulo":"Original"}
        for point in ("intent", "queue", "history", "consumed"):
            with self.subTest(point=point), TemporaryDirectory() as folder:
                queue, hist = str(Path(folder)/"q"), str(Path(folder)/"h")
                child = spawn.Process(target=_process_transfer,
                                      args=(folder, "queue" if point == "consumed" else point))
                child.start()
                child.join(30)
                self.assertEqual(child.exitcode, 71)
                time.sleep(0.04)
                if point == "consumed":
                    fm.update_json(queue, lambda rows: [], [], expected_type=list)
                with self.assertRaises(fm.JsonStateError):
                    _store_candidate(queue, hist, dict(article, titulo="Rectificado"))
                if point in ("intent", "consumed"):
                    with self.assertRaises(fm.JsonStateError):
                        _store_candidate(queue, hist, article)
                    self.assertEqual(fm.load_json(queue, []), [])
                    self.assertTrue(fm.load_json(queue+".transfer.json", {}))
                else:
                    _store_candidate(queue, hist, article)
                    self.assertEqual(fm.load_json(queue, []), [article])
                    self.assertEqual(fm.load_json(hist, []), [article])
                    self.assertEqual(fm.load_json(queue+".transfer.json", {}), {})

    @patch.dict(os.environ, SCRAPE_TRANSFER_GUARD="true")
    def test_two_producers_one_consumer(self):
        import multiprocessing
        spawn = multiprocessing.get_context("spawn")
        with TemporaryDirectory() as folder:
            children = [spawn.Process(target=_process_transfer, args=(folder, action))
                        for action in ("consume", "send", "send")]
            for child in children:
                child.start()
            for child in children:
                child.join(30)
            self.assertEqual([child.exitcode for child in children], [0,0,0])
            self.assertEqual(fm.load_json(Path(folder)/"q", []), [])
            self.assertEqual(len(fm.load_json(Path(folder)/"h", [])), 1)

    @patch.dict(os.environ,SCRAPE_TRANSFER_GUARD="true")
    def test_crash(self):
        with TemporaryDirectory() as d:
            queue,hist = str(Path(d)/"q"),str(Path(d)/"h")
            save = fm._save_json_unlocked
            def crash(path,value):
                if path==hist:
                    raise fm.JsonWriteError("corte simulado")
                return save(path,value)
            item={"url":"https://example.org/demo"}
            with patch.object(fm,"_save_json_unlocked",side_effect=crash),self.assertRaises(fm.JsonStateError):
                _store_candidate(queue,hist,item)
            self.assertEqual(fm.load_json(queue,[]),[item])
            fm.update_json(queue,lambda rows:[],[])
            with self.assertRaises(fm.JsonStateError):
                _store_candidate(queue,hist,item)
            self.assertEqual(fm.load_json(queue,[]),[])

    def test_channel(self):
        from meta import ig_client,fb_client
        flags=dict(PIPELINE_DEPLOYMENT_MODE="all",IG_PUBLISH_ENABLED="true",FB_PUBLISH_ENABLED="true",
                   WEB_PUBLISH_TARGET="node_webapp",FORMAT_REELS_LEDGER="true",FORMAT_REELS_FACEBOOK="true",
                   FORMAT_REELS_UM_ENABLED="true")
        with TemporaryDirectory() as d, patch.dict(os.environ,flags),patch.object(fr,"state_path",return_value=str(Path(d)/"f")),patch(
            "utils.r2_storage.upload_temp",return_value=("https://example.org/reel",None)), patch.object(
            ig_client,"post_reel_video_to_instagram",return_value=Mock(ok=True,external_id="ig")) as ig, patch.object(
            fb_client,"post_reel_video_to_facebook") as fb:
            def send():
                return fr.publish("um","demo",SimpleNamespace(video="demo",cover=None),"test",title="test",section="cultura",locality="")
            fb.return_value=Mock(ok=False,details={"publication_outcome":"not_published"})
            self.assertEqual(send()["fb"],"failed")
            fb.side_effect=TimeoutError()
            with self.assertRaises(TimeoutError):
                send()
            self.assertEqual(send()["fb"],"ambiguous")
            self.assertEqual((ig.call_count,fb.call_count),(1,2))
            with patch.dict(os.environ,IG_PUBLISH_ENABLED="false"):
                self.assertEqual(send()["ig"],"skipped")
            self.assertEqual((ig.call_count,fb.call_count),(1,2))


    @patch.dict(os.environ,STRICT_CHANNEL_GUARD="true",PIPELINE_DEPLOYMENT_MODE="observe",
                WEB_PUBLISH_TARGET="disabled",FB_PUBLISH_ENABLED="false",IG_PUBLISH_ENABLED="false")
    def test_no_network(self):
        from meta import fb_client,ig_client
        with patch("requests.sessions.Session.request") as client:
            for module,names in [(fb_client,("post_reel_video_to_facebook","post_photo","post_photo_story",
                    "post_to_facebook_detailed","post_photo_album","post_premium_direct_media_to_facebook",
                    "post_paparazzi_video_to_facebook")),
                    (ig_client,("post_reel_video_to_instagram","post_premium_carousel_to_instagram",
                    "post_to_instagram_detailed","post_paparazzi_carousel_to_instagram","post_story_image",
                    "post_single_image","post_image_carousel"))]:
                for name in names:
                    self.assertEqual(getattr(module,name)().error_type,"channel_disabled")
            client.assert_not_called()

    @patch.dict(os.environ,PIPELINE_DEPLOYMENT_MODE="all",IG_PUBLISH_ENABLED="true",
                FB_PUBLISH_ENABLED="true",WEB_PUBLISH_TARGET="node_webapp")
    def test_reel(self):
        from utils import fb_reels_protocol as fb
        def ok(data):
            return Mock(status_code=200,json=lambda:data)
        args=("https://graph.facebook.com/v27.0","123","fixture","https://example.org/reel","Prueba",10,Mock())
        start=ok({"video_id":"456","upload_url":"https://rupload.facebook.com/video-upload/456"})
        with patch.object(fb,"validate_public_http_url"),patch.object(fb.requests,"post") as send,patch.object(fb.requests,"get") as get:
            send.side_effect=[start,ok({"success":True}),ok({"success":True})]
            get.return_value=ok({"id":"456","status":{"video_status":"ready","publishing_phase":{"status":"complete"}}})
            self.assertTrue(fb.upload(*args).ok)
            self.assertTrue(all(c.kwargs["allow_redirects"] is False for c in send.call_args_list))
            send.side_effect=[ok({"video_id":"456","upload_url":"https://example.org/"})]
            self.assertEqual(fb.upload(*args).details["publication_outcome"],"unknown")
            self.assertEqual(send.call_count,4)
