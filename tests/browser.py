import asyncio
import os

from aiohttp.test_utils import TestServer
from playwright.async_api import async_playwright, expect

from app import build
from screen import REASONS


def test_language_switch():
    asyncio.run(exercise())


async def exercise():
    async with TestServer(build()) as server, async_playwright() as pw:
        browser = await pw.chromium.launch(
            executable_path=os.getenv("MOTION_ATLAS_CHROMIUM"),
            args=["--enable-unsafe-swiftshader"],
        )
        page = await browser.new_page(locale="en-US")
        errors = []
        page.on("pageerror", lambda error: errors.append(error))
        url = str(server.make_url("/"))
        await page.goto(url)
        await expect(page.locator("#hits")).to_have_text("10 motions")
        assert await page.evaluate(
            "labels => labels.every(s => t(s) !== s)", list(REASONS.values())
        )
        await page.select_option("#category", "Jump")
        await page.fill("#query", "HOP")
        await expect(page.locator("#list mark")).to_have_text("hop")
        await page.click("#list button")
        await expect(page.locator("#name")).to_have_text("Left hop")
        await page.fill("#frame", "32")
        await page.press("#frame", "Enter")
        await page.click("#mark")
        await expect(page.locator("#mark")).to_have_text("Set B")

        await page.click("#language")
        await expect(page.locator("html")).to_have_attribute("lang", "zh-CN")
        await expect(page.locator("#mark")).to_have_text("设终点")
        await expect(page.locator("#hits")).to_have_text("1 个动作")
        await expect(page.locator("#list .active span")).to_have_text("Left hop")
        await expect(page.locator("#query")).to_have_value("HOP")
        await expect(page.locator("#category")).to_have_value("Jump")
        await expect(page.locator("#frame")).to_have_value("32")
        await page.fill("#frame", "93")
        await page.press("#frame", "Enter")
        await page.click("#mark")
        await page.wait_for_function("state.playing && state.b === 93")
        await page.click("#language")
        await expect(page.locator("#mark")).to_have_text("Clear")
        assert await page.evaluate("state.playing && state.a === 32 && state.b === 93")
        await page.click("#playBtn")
        await page.fill("#query", "[.*")
        await expect(page.locator("#list")).to_have_text("No matching motions")

        await page.set_viewport_size({"width": 390, "height": 844})
        await page.click("#language")
        await page.click("#menu")
        await expect(page.locator("#list")).to_have_text("没有匹配的动作")
        await page.goto(url)
        await expect(page.locator("#hits")).to_have_text("10 个动作")
        await page.goto(url + "?lang=en")
        await expect(page.locator("#hits")).to_have_text("10 motions")
        await page.click("#details")
        await expect(page.locator("#infoBox")).to_contain_text("Shortcuts")
        await browser.close()
        assert not errors
