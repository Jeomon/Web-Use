import asyncio
import socket
from pathlib import Path
from urllib.parse import quote

import pytest

from src.agent.browser import Browser, BrowserConfig
from src.agent.tools.service import click_tool, type_tool

try:
    CHROME = Browser(BrowserConfig(browser='chrome'))._get_executable()
except FileNotFoundError:
    CHROME = ''

pytestmark = pytest.mark.skipif(not Path(CHROME).is_file(), reason='needs Chrome')

BOX = 'position:absolute;left:100px;width:200px;height:40px'
HIT = "this.setAttribute('data-hit', 1)"
# The svg xpath matches nothing and the fb:like xpath makes document.evaluate throw.
# Centring "under-bar" would put it beneath the fixed bar.
PAGE = f'''<!DOCTYPE html><body style="margin:0"><div style="height:3000px;position:relative">
<button style="{BOX};top:220px" onclick="{HIT}">button</button>
<svg style="{BOX};top:270px"><a href="#" aria-label="svg" onclick="{HIT}"><rect width="200" height="40"/></a></svg>
<fb:like role="button" tabindex="0" style="{BOX};top:320px" onclick="{HIT}">namespaced</fb:like>
<input aria-label="field" style="{BOX};top:370px">
<button style="{BOX};left:400px;top:370px" onclick="{HIT}">under-bar</button></div>
<div style="position:fixed;left:400px;width:200px;top:40%;height:20%;background:red"></div>'''


def _free_port() -> int:
    with socket.socket() as s:
        s.bind(('127.0.0.1', 0))
        return s.getsockname()[1]


@pytest.mark.parametrize('scroll_y', [0, 30])
def test_click_and_type_reach_the_element(tmp_path, scroll_y):
    (tmp_path / 'Default').mkdir()  # otherwise the user's real cookies are copied in

    async def run():
        browser = Browser(BrowserConfig(
            browser='chrome', headless=True, cdp_port=_free_port(), user_data_dir=str(tmp_path),
        ))

        async def index_of(name):
            await browser.execute_script(f'window.scrollTo(0, {scroll_y})')
            state = await browser.get_state(use_vision=False)
            return [n.name for n in state.dom_state.interactive_nodes].index(name)

        try:
            await browser.ensure_open()
            await browser.send('Page.navigate', {'url': 'data:text/html,' + quote(PAGE)},
                               session_id=browser._get_current_session_id())
            await asyncio.sleep(1)
            for name in ('button', 'svg', 'namespaced', 'under-bar'):
                await click_tool.function(index=await index_of(name), session=browser)
            await type_tool.function(index=await index_of('field'), text='new', session=browser)
            return await browser.execute_script(
                "[document.querySelectorAll('[data-hit]').length, document.querySelector('input').value]"
            )
        finally:
            await browser.close()

    assert asyncio.run(run()) == [4, 'new']
