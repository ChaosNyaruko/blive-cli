# blive-cli

Simple CLI for reading Bilibili Live danmaku from a room and printing events to stdout.

简易命令行工具，用于连接 Bilibili 直播间并在终端输出弹幕等事件。

## Usage

Default room is `104`:

```bash
uv run python danmaku.py
```

Use another room ID or short ID:

```bash
uv run python danmaku.py 104
```

Show diagnostic logs:

```bash
uv run python danmaku.py 104 --verbose
```

## Login Cookie

Without login, Bilibili may mask usernames and UIDs. To see full usernames, pass your Bilibili `SESSDATA` cookie:

```bash
BILIBILI_SESSDATA='your_sessdata_value' uv run python danmaku.py 104
```

or:

```bash
uv run python danmaku.py 104 --sessdata 'your_sessdata_value'
```

Treat `SESSDATA` like a password. Do not commit it, paste it into chat, or share it in logs.

## 中文说明

默认连接直播间 `104`：

```bash
uv run python danmaku.py
```

指定其他直播间 ID 或短号：

```bash
uv run python danmaku.py 104
```

显示诊断日志：

```bash
uv run python danmaku.py 104 --verbose
```

未登录时，Bilibili 可能会隐藏用户名和 UID。若需要显示完整用户名，可以传入 Bilibili 的 `SESSDATA` Cookie：

```bash
BILIBILI_SESSDATA='your_sessdata_value' uv run python danmaku.py 104
```

或者：

```bash
uv run python danmaku.py 104 --sessdata 'your_sessdata_value'
```

请把 `SESSDATA` 当作密码处理，不要提交到 Git、粘贴到聊天窗口，或写入公开日志。

## Notes

This project uses the newer `xfgryujk/blivedm` Git version because Bilibili's current live APIs require updated room initialization, `buvid`, and WBI signing behavior.

本项目使用较新的 `xfgryujk/blivedm` Git 版本，因为当前 Bilibili 直播接口需要更新后的房间初始化、`buvid` 和 WBI 签名逻辑。
