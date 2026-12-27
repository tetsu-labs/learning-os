"""Load the unpacked MV3 extension in a real Chromium browser.
Synthetic Ping-t page only; no private question/cookie or Anki data in CI.
"""
import os
import re
import socket
import threading
import time
from pathlib import Path

import pytest
import uvicorn
from fastapi import FastAPI
from playwright.sync_api import expect

from backend.app import glossary

EXT = Path(__file__).resolve().parents[1] / "extension"

@pytest.fixture
def local_api():
    app = FastAPI()
    app.include_router(glossary.router)
    sock = socket.socket()
    sock.setsockopt(socket.SOL_SOCKET, socket.SO_REUSEADDR, 1)
    sock.bind(("127.0.0.1", 8000))
    config = uvicorn.Config(app, log_level="warning", lifespan="off")
    server = uvicorn.Server(config)
    thread = threading.Thread(target=server.run, kwargs={"sockets": [sock]}, daemon=True)
    thread.start()
    try:
        deadline = time.monotonic() + 10
        while not server.started and time.monotonic() < deadline:
            time.sleep(.05)
        assert server.started
        yield
    finally:
        server.should_exit = True
        thread.join(timeout=10)
        sock.close()
        glossary._recent.clear()

def shadow_text(cdp):
    root = cdp.send("DOM.getDocument", {"depth": -1, "pierce": True})["root"]
    def walk(node):
        yield node.get("nodeValue", "")
        for child in node.get("children", []) + node.get("shadowRoots", []):
            yield from walk(child)
    return " ".join(walk(root))

def eventually(page, predicate):
    deadline = time.monotonic() + 25
    while time.monotonic() < deadline:
        if predicate():
            return
        page.wait_for_timeout(100)
    raise AssertionError("Expected browser state not reached")

def test_glossary_browser(playwright, tmp_path, monkeypatch, local_api):
    monkeypatch.setenv("LEARNING_OS_GLOSSARY_PROVIDER", "chatgpt")
    monkeypatch.delenv("OPENAI_API_KEY", raising=False)
    calls = []
    connected = False
    def fake_status():
        return {"connected": connected, "pending": False, "account": "test@example.invalid" if connected else "", "error": ""}
    monkeypatch.setattr(glossary.chatgpt_plan, "status", fake_status)
    def fake(term, domain):
        calls.append((term, domain))
        return "テスト用AI定義。"
    monkeypatch.setattr(glossary.chatgpt_plan, "definition", fake)
    context = playwright.chromium.launch_persistent_context(
        str(tmp_path / "profile"), channel="chromium", headless=True,
        args=["--disable-extensions-except=" + str(EXT), "--load-extension=" + str(EXT)])
    try:
        worker = context.service_workers[0] if context.service_workers else context.wait_for_event("serviceworker")
        eid = worker.url.split("/")[2]
        options = context.new_page()
        options.goto(f"chrome-extension://{eid}/glossary-options.html")
        expect(options.locator("#count")).to_contain_text("0件登録")
        expect(options.locator("#authStatus")).to_contain_text("ChatGPT未接続")
        options.locator("#files").set_input_files({
            "name": "01_CCNA.tsv", "mimeType": "text/tab-separated-values",
            "buffer": "OSPF\t<b>リンクステート型</b>\nVLAN\t仮想LAN\n".encode()})
        options.locator("#import").click()
        expect(options.locator("#status")).to_contain_text("合計 2件")
        options.locator("#search").fill("OSPF")
        expect(options.locator("#results")).to_contain_text("リンクステート型")
        options.locator("#auto").check()
        options.locator("#save").click()
        expect(options.locator("#status")).to_have_text("設定を保存しました")
        context.route("https://mondai.ping-t.com/**", lambda route: route.fulfill(
            status=200, content_type="text/html", body="""<html><body>
            <p><span id="known">OSPF</span></p>
            <p style="margin-top:100px"><span id="unknown">TestUnknownTerm</span></p>
            <p style="margin-top:100px"><span id="hover">HoverUnknownTerm</span></p>
            </body></html>"""))
        page = context.new_page()
        page.goto("https://mondai.ping-t.com/test-fixture")
        cdp = context.new_cdp_session(page)
        page.locator("#known").dblclick()
        eventually(page, lambda: "リンクステート型" in shadow_text(cdp))
        assert calls == []
        page.keyboard.press("Escape")
        page.locator("#unknown").dblclick()
        eventually(page, lambda: "AI未設定" in shadow_text(cdp))
        assert calls == []
        connected = True
        options.locator("#authCheck").click()
        expect(options.locator("#authStatus")).to_contain_text("接続済み")
        page.keyboard.press("Escape")
        page.locator("#unknown").dblclick()
        eventually(page, lambda: "テスト用AI定義" in shadow_text(cdp))
        assert calls == [("TestUnknownTerm", "ccna")]
        options.reload()
        expect(options.locator("#count")).to_contain_text("3件登録")
        options.locator("#search").fill("TestUnknownTerm")
        expect(options.locator("#results")).to_contain_text("AI生成（未校閲）")
        page.keyboard.press("Escape")
        page.locator("#unknown").dblclick()
        eventually(page, lambda: "テスト用AI定義" in shadow_text(cdp))
        assert calls == [("TestUnknownTerm", "ccna")]
        page.keyboard.press("Escape")
        page.keyboard.down("Alt")
        page.locator("#hover").hover()
        eventually(page, lambda: "辞書に未登録" in shadow_text(cdp))
        page.keyboard.up("Alt")
        assert len(calls) == 1
    finally:
        context.close()

@pytest.mark.skipif(not os.environ.get("OPENAI_API_KEY"), reason="No live OpenAI API key configured")
def test_live_provider():
    # Explicit opt-in by setting API key; no private data, at most one live request.
    answer = glossary.request_definition("OSPF", "ccna", os.environ["OPENAI_API_KEY"])
    assert isinstance(answer, str) and len(answer.strip()) > 10
