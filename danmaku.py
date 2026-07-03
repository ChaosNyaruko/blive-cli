import argparse
import asyncio
import http.cookies
import logging
import os
import signal
from typing import Optional

import aiohttp
import blivedm
import blivedm.models.web as web_models


DEFAULT_ROOM_ID = 3723130


class Handler(blivedm.BaseHandler):
    def _on_heartbeat(
        self,
        client: blivedm.BLiveClient,
        message: web_models.HeartbeatMessage,
    ):
        print(f"[heartbeat] room={client.room_id}", flush=True)

    def _on_danmaku(
        self,
        client: blivedm.BLiveClient,
        message: web_models.DanmakuMessage,
    ):
        print(f"[danmaku] {message.uname}: {message.msg}", flush=True)

    def _on_gift(
        self,
        client: blivedm.BLiveClient,
        message: web_models.GiftMessage,
    ):
        print(
            f"[gift] {message.uname} sent {message.gift_name} x{message.num}",
            flush=True,
        )

    def _on_user_toast_v2(
        self,
        client: blivedm.BLiveClient,
        message: web_models.UserToastV2Message,
    ):
        if message.source != 2:
            print(
                f"[guard] {message.username} guard_level={message.guard_level}",
                flush=True,
            )

    def _on_super_chat(
        self,
        client: blivedm.BLiveClient,
        message: web_models.SuperChatMessage,
    ):
        print(
            f"[super-chat ¥{message.price}] {message.uname}: {message.message}",
            flush=True,
        )


def parse_args() -> argparse.Namespace:
    parser = argparse.ArgumentParser(
        description="Print Bilibili live danmaku messages to stdout.",
    )
    parser.add_argument(
        "room_id",
        type=int,
        nargs="?",
        default=DEFAULT_ROOM_ID,
        help=f"Bilibili live room ID or short ID. Defaults to {DEFAULT_ROOM_ID}.",
    )
    parser.add_argument(
        "--sessdata",
        default=os.getenv("BILIBILI_SESSDATA", ""),
        help=(
            "Optional Bilibili SESSDATA cookie. You can also set "
            "BILIBILI_SESSDATA. Without it, Bilibili may mask usernames/UIDs."
        ),
    )
    parser.add_argument(
        "--heartbeat-interval",
        type=float,
        default=10,
        help="WebSocket heartbeat interval in seconds.",
    )
    parser.add_argument(
        "--verbose",
        action="store_true",
        help="Show blivedm diagnostic logs.",
    )
    return parser.parse_args()


def make_session(sessdata: str) -> aiohttp.ClientSession:
    cookies = http.cookies.SimpleCookie()
    if sessdata:
        cookies["SESSDATA"] = sessdata
        cookies["SESSDATA"]["domain"] = "bilibili.com"

    session = aiohttp.ClientSession(timeout=aiohttp.ClientTimeout(total=10))
    if cookies:
        session.cookie_jar.update_cookies(cookies)
    return session


async def run(
    room_id: int,
    *,
    sessdata: str = "",
    heartbeat_interval: float = 10,
):
    session: Optional[aiohttp.ClientSession] = None
    client: Optional[blivedm.BLiveClient] = None

    stop_event = asyncio.Event()
    loop = asyncio.get_running_loop()
    for sig in (signal.SIGINT, signal.SIGTERM):
        try:
            loop.add_signal_handler(sig, stop_event.set)
        except NotImplementedError:
            pass

    session = make_session(sessdata)
    client = blivedm.BLiveClient(
        room_id,
        session=session,
        heartbeat_interval=heartbeat_interval,
    )
    client.set_handler(Handler())

    print(f"Connecting to Bilibili live room {room_id}...", flush=True)
    client.start()

    try:
        done, pending = await asyncio.wait(
            {asyncio.create_task(client.join()), asyncio.create_task(stop_event.wait())},
            return_when=asyncio.FIRST_COMPLETED,
        )
        for task in pending:
            task.cancel()
        await asyncio.gather(*done, return_exceptions=True)
        await asyncio.gather(*pending, return_exceptions=True)
    finally:
        if client is not None:
            await client.stop_and_close()
        if session is not None:
            await session.close()


def main():
    args = parse_args()
    logging.basicConfig(
        level=logging.INFO if args.verbose else logging.ERROR,
        format="%(asctime)s %(levelname)s %(name)s: %(message)s",
    )
    asyncio.run(
        run(
            args.room_id,
            sessdata=args.sessdata,
            heartbeat_interval=args.heartbeat_interval,
        )
    )


if __name__ == "__main__":
    main()
