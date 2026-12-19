#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
Module: tests/test_lcm_data_service.py
Purpose: Unit tests of the resident data service (CRP-382 S1): caller authentication, registered views only, document
         key check, payload revision and change detection.
Path: LCM_Inventory/tests/test_lcm_data_service.py
Authors: Rolf, Claude
Version: 10.8.0
Date: 2026-12-19
"""

import json
import os
import shutil
import sys
import tempfile
import threading
import time
import unittest
import urllib.error
import urllib.request

sys.stdout.reconfigure(encoding="utf-8")
sys.path.insert(0, os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), "tools"))
import lcm_data_service as svc  # noqa: E402

KEY = "a" * 64


class DataServiceTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.tmp = tempfile.mkdtemp(prefix="lcm-data-service-")
        cls.key_path = os.path.join(cls.tmp, "do.key")
        with open(cls.key_path, "w", encoding="ascii") as fh:
            fh.write(KEY)
        cls.tools_copy = os.path.join(cls.tmp, "tools.db")
        shutil.copyfile(svc.TOOLS_DB, cls.tools_copy)
        store = svc.DataStore(tools_db=cls.tools_copy)
        cls.service = svc.Service(0, 1, cls.key_path, None, store=store)
        cls.thread = threading.Thread(target=cls.service.serve, kwargs={"watch": False}, daemon=True)
        cls.thread.start()
        for _ in range(100):
            if cls.service.server is not None:
                break
            time.sleep(0.05)
        cls.base = "http://127.0.0.1:{0}".format(cls.service.server.server_address[1])

    @classmethod
    def tearDownClass(cls):
        cls.service.stop("tests done")
        cls.thread.join(5)
        shutil.rmtree(cls.tmp, ignore_errors=True)

    def call(self, path, key=KEY, headers=None, method="GET"):
        req = urllib.request.Request(self.base + path, method=method, data=b"" if method == "POST" else None)
        if key:
            req.add_header(svc.KEY_HEADER, key)
        for k, v in (headers or {}).items():
            req.add_header(k, v)
        try:
            with urllib.request.urlopen(req, timeout=30) as resp:
                return resp.status, dict(resp.headers), resp.read()
        except urllib.error.HTTPError as err:
            with err:
                return err.code, dict(err.headers), err.read()

    def test_requires_key(self):
        self.assertEqual(self.call("/health", key=None)[0], 401)
        self.assertEqual(self.call("/health", key="b" * 64)[0], 401)
        status, _, body = self.call("/health")
        self.assertEqual(status, 200)
        self.assertEqual(json.loads(body)["status"], "ONLINE")

    def test_refuses_browser_requests_even_with_key(self):
        self.assertEqual(self.call("/health", headers={"Origin": "http://127.0.0.1:9876"})[0], 403)
        self.assertEqual(self.call("/health", headers={"Sec-Fetch-Mode": "cors"})[0], 403)

    def test_only_registered_views(self):
        self.assertEqual(self.call("/view/sqlite_master")[0], 404)
        self.assertEqual(self.call("/payload?views=document")[0], 404)
        self.assertEqual(self.call("/payload?views=")[0], 404)

    def test_document_key_must_be_indexed(self):
        self.assertEqual(self.call("/view/document?key=../LCM_Inventory/secrets.json")[0], 404)
        status, _, body = self.call("/view/documents")
        self.assertEqual(status, 200)
        keys = json.loads(body)["data"]
        self.assertIn("LCM_Inventory/docs/Implementation.md", keys)
        status, _, body = self.call("/view/document?key=LCM_Inventory/docs/Implementation.md")
        self.assertEqual(status, 200)
        self.assertIn("Implementation", json.loads(body)["data"]["content"])

    def test_payload_shape_and_revision(self):
        status, _, body = self.call("/revision?views=proposals,documents")
        self.assertEqual(status, 200)
        info = json.loads(body)
        status, headers, body = self.call("/payload?views=proposals,documents")
        self.assertEqual(status, 200)
        self.assertEqual(headers["X-LCM-Data-Revision"], info["revision"])
        payload = json.loads(body)
        self.assertIsInstance(payload["proposals"]["proposals"], list)
        self.assertGreater(len(payload["proposals"]["proposals"]), 0)
        self.assertIsInstance(payload["documents"], list)
        self.assertTrue(info["asOf"])
        self.assertIn("proposals.db", info["source"])

    def test_sqlite_view_revision_follows_the_file(self):
        _, _, body = self.call("/view/atoms")
        first = json.loads(body)
        self.assertIsInstance(first["data"], list)
        st = os.stat(self.tools_copy)
        os.utime(self.tools_copy, ns=(st.st_atime_ns, st.st_mtime_ns + 2_000_000_000))
        _, _, body = self.call("/view/atoms")
        self.assertNotEqual(json.loads(body)["revision"], first["revision"])

    def test_ledger_revision_follows_the_text_files(self):
        blobs = os.path.join(self.tmp, "blobs")
        os.makedirs(os.path.join(blobs, "001_CRP-1"))
        store = svc.DataStore(blobs_root=blobs)
        first = store.revision("proposals")[0]
        self.assertEqual(store.revision("proposals")[0], first)
        path = os.path.join(blobs, "001_CRP-1", "details.md")
        with open(path, "w", encoding="utf-8") as fh:
            fh.write("text written after the commit")
        second = store.revision("proposals")[0]
        self.assertNotEqual(second, first)
        os.remove(path)
        self.assertNotEqual(store.revision("proposals")[0], second)

    def test_review_receipts_filter(self):
        status, _, body = self.call("/view/review_receipts?tag=BUG-417&sha=&names=")
        self.assertEqual(status, 200)
        receipts = json.loads(body)["data"]
        self.assertTrue(all("BUG-417" in r["content"] for r in receipts))

    def test_key_file_change_is_picked_up(self):
        new_key = "c" * 64
        with open(self.key_path, "w", encoding="ascii") as fh:
            fh.write(new_key)
        st = os.stat(self.key_path)
        os.utime(self.key_path, ns=(st.st_atime_ns, st.st_mtime_ns + 1_000_000_000))
        try:
            self.assertEqual(self.call("/health")[0], 401)
            self.assertEqual(self.call("/health", key=new_key)[0], 200)
        finally:
            with open(self.key_path, "w", encoding="ascii") as fh:
                fh.write(KEY)
            st = os.stat(self.key_path)
            os.utime(self.key_path, ns=(st.st_atime_ns, st.st_mtime_ns + 1_000_000_000))


if __name__ == "__main__":
    unittest.main(verbosity=2)
