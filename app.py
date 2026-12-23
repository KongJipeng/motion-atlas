import argparse
import asyncio
import logging
import time
from pathlib import Path

import numpy as np
import viser
from aiohttp import ClientSession, WSMsgType, web

from catalog import DEMO, ROOT, Catalog
from motion import align, load
from scene import VIEWS, Scene

STATIC = Path(__file__).parent / "static"
CLIENT = Path(viser.__file__).parent / "client/build/index.html"
SPEEDS = (0.1, 0.25, 0.5, 1, 1.5, 2)


def graph(values):
    t = np.linspace(0, len(values) - 1, min(len(values), 1400)).round().astype(int)
    return values[t].round(4).tolist()


class EmptyReview(ValueError):
    pass


def initial_selection(catalog, review):
    if review:
        if not catalog.support:
            raise ValueError("未加载 BONES-SEED 筛选结果，请检查 environment_audit.csv")
        ids = catalog.search("BONES-SEED", "", "", "", "review")
        if not ids:
            raise EmptyReview(
                "BONES-SEED 待复核清单为空。浏览已分类动作时请去掉 --review。"
            )
        return catalog.items[ids[0]], 0, {"source": "BONES-SEED", "support": "review"}
    return catalog.items[0], 0, {}


class Viewer:
    def __init__(self, review=False, root=DEMO):
        self.catalog = Catalog(root)
        entry, frame, self.filters = initial_selection(self.catalog, review)
        self.scene = Scene()
        self.clients = set()
        self.busy = False
        self.loop = True
        self.center = True
        self.grid = True
        self.speed = 1
        self.playing = False
        self.install(align(load(entry)), frame, "pair")

    def install(self, clip, frame, mode):
        e = clip.entry
        self.frame = min(max(frame, 0), e.frames - 1)
        self.mode = "robot" if not clip.body else "human" if clip.qpos is None else mode
        self.scene.prepare(clip)
        if getattr(self, "entry", None) != e:
            self.mark_a = self.mark_b = None
        self.entry = e
        self.details = dict(
            **e.brief(),
            source=e.source,
            screening=self.catalog.screening(e),
            kind=clip.kind,
            frames=e.frames,
            fps=e.fps,
            variant="instinct" if e.alternate and clip.path == e.alternate else "gmr",
            bvh=e.human,
            path=clip.path,
            humanZ=graph(clip.body.xyz[:, 0, 2]) if clip.body else [],
            robotZ=graph(clip.qpos[:, 2]) if clip.qpos is not None else [],
        )
        self.render()

    def render(self):
        self.scene.render(self.frame, self.mode, self.center, self.grid)

    def state(self):
        clip = self.scene.clip
        human = float(clip.body.xyz[self.frame, 0, 2]) if clip.body else None
        robot = float(clip.qpos[self.frame, 2]) if clip.qpos is not None else None
        return {
            "humanHeight": human,
            "robotHeight": robot,
            "frame": self.frame,
            "playing": self.playing,
            "loop": self.loop,
            "a": self.mark_a,
            "b": self.mark_b,
            "speed": self.speed,
            "mode": self.mode,
            "center": self.center,
            "grid": self.grid,
            "busy": self.busy,
            "view": self.scene.view,
        }

    async def broadcast(self, details=False):
        packet = self.state()
        if details:
            packet["clip"] = self.details
        for client in tuple(self.clients):
            try:
                await client.send_json(packet)
            except ConnectionError:
                self.clients.discard(client)

    async def query(self, request):
        p = request.query
        src = p.get("source", self.entry.source)
        if src not in self.catalog.groups:
            raise web.HTTPBadRequest()
        ids = await asyncio.to_thread(
            self.catalog.search,
            src,
            p.get("q", "")[:120],
            p.get("category", ""),
            p.get("mirror", ""),
            p.get("support", ""),
        )
        try:
            offset = max(0, int(p.get("offset", 0)))
        except ValueError:
            raise web.HTTPBadRequest() from None
        return web.json_response(
            {
                "total": len(ids),
                "items": [
                    self.catalog.items[i].brief() for i in ids[offset : offset + 60]
                ],
            }
        )

    async def command(self, cmd):
        op = cmd["op"]
        val = cmd.get("value")
        if self.busy:
            return
        if op == "load":
            if not isinstance(val, int) or not 0 <= val < len(self.catalog.items):
                raise ValueError("动作编号无效")
            entry = self.catalog.items[val]
            alt = cmd.get("variant") == "instinct" and bool(entry.alternate)
            self.busy = True
            self.playing = False
            await self.broadcast()
            try:
                clip = await asyncio.to_thread(lambda: align(load(entry, alt)))
                same = entry == self.entry
                self.install(
                    clip, self.frame if same else 0, self.mode if same else "pair"
                )
            finally:
                self.busy = False
                await self.broadcast(True)
            return
        if op == "play":
            self.playing = bool(val)
            first, last = self.bounds()
            if self.playing and not first <= self.frame < last:
                self.frame = first
        elif op == "mark":
            if self.mark_b is not None or self.mark_a == self.frame:
                self.mark_a = self.mark_b = None
            elif self.mark_a is None:
                self.mark_a = self.frame
            else:
                self.mark_a, self.mark_b = sorted((self.frame, self.mark_a))
                self.frame = self.mark_a
                self.loop = self.playing = True
        elif op == "seek":
            self.playing = False
            self.frame = max(0, min(self.entry.frames - 1, int(val)))
        elif op == "speed" and val in SPEEDS:
            self.speed = val
        elif op in ("center", "grid", "loop"):
            setattr(self, op, bool(val))
        elif op == "view" and val in VIEWS:
            self.scene.reset_camera(val)
        elif op == "mode" and val in ("pair", "human", "robot"):
            if (val != "robot" and not self.entry.human) or (
                val != "human" and not self.entry.robot
            ):
                raise ValueError("当前动作不含所选数据")
            self.mode = val
        else:
            raise ValueError("无法识别操作")
        self.reference = time.monotonic()
        self.start_frame = self.frame
        self.render()
        await self.broadcast()

    async def control(self, request):
        ws = web.WebSocketResponse(heartbeat=30, max_msg_size=4096)
        await ws.prepare(request)
        self.clients.add(ws)
        try:
            await ws.send_json(
                dict(
                    **self.state(),
                    clip=self.details,
                    sources=self.catalog.info,
                    filters=self.filters,
                )
            )
            async for msg in ws:
                if msg.type != WSMsgType.TEXT:
                    break
                try:
                    await self.command(msg.json())
                except Exception as exc:
                    logging.getLogger(__name__).exception("操作失败")
                    await ws.send_json({"error": str(exc)})
        finally:
            self.clients.discard(ws)
            if not self.clients:
                self.playing = False
        return ws

    def bounds(self):
        if self.mark_b is not None:
            return self.mark_a, self.mark_b
        return 0, self.entry.frames - 1

    async def playback(self):
        while True:
            await asyncio.sleep(1 / 60 if self.playing else 0.04)
            if not self.playing or self.busy:
                continue
            f = self.start_frame + int(
                (time.monotonic() - self.reference) * self.entry.fps * self.speed
            )
            first, last = self.bounds()
            if f > last and not self.loop:
                self.playing = False
                f = last
            f = first + (f - first) % (last - first + 1)
            if f != self.frame or not self.playing:
                self.frame = f
                self.render()
                await self.broadcast()

    async def lifespan(self, app):
        task = asyncio.create_task(self.playback())
        async with ClientSession() as self.session:
            yield
            task.cancel()
            await asyncio.gather(task, return_exceptions=True)
            self.scene.server.stop()

    async def viewport(self, request):
        if request.headers.get("Upgrade", "").lower() != "websocket":
            return web.FileResponse(CLIENT)
        protocols = [
            p.strip()
            for p in request.headers.get("Sec-WebSocket-Protocol", "").split(",")
            if p
        ]
        port = self.scene.server.get_port()
        async with self.session.ws_connect(
            f"http://127.0.0.1:{port}", protocols=protocols, max_msg_size=0
        ) as upstream:
            ws = web.WebSocketResponse(protocols=protocols, max_msg_size=0)
            await ws.prepare(request)
            tasks = [
                asyncio.create_task(relay(ws, upstream)),
                asyncio.create_task(relay(upstream, ws)),
            ]
            try:
                await asyncio.wait(tasks, return_when=asyncio.FIRST_COMPLETED)
            finally:
                for task in tasks:
                    task.cancel()
                await asyncio.gather(*tasks, return_exceptions=True)
        return ws


async def relay(source, dest):
    async for msg in source:
        if msg.type == WSMsgType.BINARY:
            await dest.send_bytes(msg.data)
        elif msg.type == WSMsgType.TEXT:
            await dest.send_str(msg.data)
        else:
            break


@web.middleware
async def local_only(request, handler):
    if request.url.host not in ("127.0.0.1", "localhost", "::1"):
        raise web.HTTPForbidden()
    if request.headers.get("Origin") not in (None, str(request.url.origin())):
        raise web.HTTPForbidden()
    return await handler(request)


async def index(_):
    return web.FileResponse(STATIC / "index.html")


def build(review=False, root=DEMO):
    app = web.Application(middlewares=[local_only])
    viewer = Viewer(review=review, root=root)
    app.cleanup_ctx.append(viewer.lifespan)
    app.router.add_get("/", index)
    app.router.add_static("/static", STATIC)
    app.router.add_get("/api/clips", viewer.query)
    app.router.add_get("/control", viewer.control)
    app.router.add_get("/scene", viewer.viewport)
    return app


if __name__ == "__main__":
    parser = argparse.ArgumentParser()
    parser.add_argument("--port", type=int, default=8082)
    parser.add_argument(
        "--data",
        type=Path,
        help="Directory containing clips.csv or local dataset indexes",
    )
    parser.add_argument(
        "--review",
        action="store_true",
        help="Open the first BONES-SEED clip pending review",
    )
    args = parser.parse_args()
    try:
        app = build(
            review=args.review, root=args.data or (ROOT if args.review else DEMO)
        )
    except EmptyReview as exc:
        parser.exit(0, f"{exc}\n")
    except (ValueError, FileNotFoundError) as exc:
        parser.error(str(exc))
    web.run_app(app, host="127.0.0.1", port=args.port, access_log=None)
