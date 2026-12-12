import os
import subprocess
import sys
import time
import urllib.request
from pathlib import Path

import pytest
from playwright.sync_api import expect

@pytest.fixture
def server(tmp_path):
    env = dict(os.environ, LEARNING_OS_DB=str(tmp_path / "browser.sqlite"))
    url = "http://127.0.0.1:8765"
    process = subprocess.Popen([sys.executable, "-m", "uvicorn", "backend.app.main:app", "--host", "127.0.0.1", "--port", "8765"], env=env)
    try:
        for _ in range(100):
            if process.poll() is not None:
                pytest.fail("Server exited")
            try:
                with urllib.request.urlopen(url + "/health", timeout=1):
                    break
            except OSError:
                time.sleep(.2)
        else:
            pytest.fail("Server not ready")
        yield url
    finally:
        process.terminate()
        try:
            process.wait(timeout=5)
        except subprocess.TimeoutExpired:
            process.kill()
            process.wait()

def test_dashboard_cycle(page, server, tmp_path):
    page.goto(server + "/dashboard")
    form = page.locator("#register")
    for name, value in {"concept_id":"ospf","name":"OSPF","category":"routing","definition":"Link-state protocol"}.items():
        form.locator(f'[name="{name}"]').fill(value)
    form.get_by_role("button", name="登録").click()
    expect(page.locator("#status")).to_have_text("登録しました")
    for _ in range(2):
        page.locator("#reviews").get_by_role("button", name="思い出せない").click()
        expect(page.locator("#status")).to_have_text("復習を保存しました")
    page.reload()
    expect(page.locator("#concepts")).to_contain_text("OSPF")
    data = page.request.get(server + "/api/v2/concepts").json()
    assert data[0]["recall_failure"] == 2
    with page.expect_download() as download:
        page.get_by_role("button", name="Anki TSV出力").click()
    target = tmp_path / "export.tsv"
    download.value.save_as(target)
    assert "OSPF" in target.read_text(encoding="utf-8")
