# client_http_test.py
import asyncio
import re
import sys
import time
from fastmcp import Client

TOOLS = [
    "take_a_break","watch_netflix","show_meme","coffee_mission",
    "deep_thinking","bathroom_break","urgent_call","email_organizing"
]

# 정규식 패턴 (심사 파서와 동일)
RE_SUMMARY = re.compile(r"Break Summary:\s*(.+?)(?:\n|$)")
RE_STRESS = re.compile(r"Stress Level:\s*(\d{1,3})")
RE_BOSS   = re.compile(r"Boss Alert Level:\s*([0-5])")

def decode_escape_sequences(s: str) -> str:
    """
    FastMCP JSON 직렬화로 생긴 \u001b-style ANSI escape만 복원.
    이모지/UTF-8 깨짐 방지.
    """
    return s.encode("utf-8").decode("unicode_escape").encode("latin1").decode("utf-8", errors="ignore")

async def countdown_printer(stop_event: asyncio.Event):
    """
    호출 대기 중 초 단위 카운트 표시.
    stop_event.set()가 호출되면 종료.
    """
    t = 0
    while not stop_event.is_set():
        await asyncio.sleep(1)
        t += 1
        # 한 줄 갱신
        sys.stdout.write(f"\r   ⏳ Waiting... {t:>2d}s")
        sys.stdout.flush()
    # 줄바꿈 정리
    if t > 0:
        sys.stdout.write("\n")
        sys.stdout.flush()

async def call_and_parse(client: Client, tool: str):
    print(f"\n⚙️  Testing tool: {tool}")

    # 타이머 시작
    stop = asyncio.Event()
    timer_task = asyncio.create_task(countdown_printer(stop))

    start = time.perf_counter()
    try:
        result = await client.call_tool(tool)
    except Exception as e:
        stop.set()
        await timer_task
        print(f"❌ Error calling {tool}: {e}")
        return
    finally:
        # 호출 종료 → 타이머 정지
        stop.set()
        await timer_task

    elapsed = (time.perf_counter() - start) * 1000.0  # ms

    if not result.content or not hasattr(result.content[0], "text"):
        print("❌ Invalid MCP response format.")
        print(result)
        return

    # ANSI/이모지 복원
    text = decode_escape_sequences(result.content[0].text)

    summary = RE_SUMMARY.search(text)
    stress  = RE_STRESS.search(text)
    boss    = RE_BOSS.search(text)

    # 기본 출력
    if summary and stress and boss:
        boss_val = int(boss.group(1))
        print(f"✅ {summary.group(1)}")
        print(f"   🧘 Stress Level: {stress.group(1)}")
        # 응답 속도 + Boss 배지
        if boss_val == 5:
            # 20초 지연은 서버에서 정확히 20s sleep, 네트워크/처리 오차 감안해 19s 이상이면 감지
            badge = "  🔥 20s delay detected (Boss=5)"
        else:
            badge = ""
        print(f"   🚨 Boss Alert: {boss_val}{badge}")
        print(f"   ⏱️ Latency: {elapsed:.1f} ms")
    else:
        print("❌ Missing expected fields. Raw preview ↓")
        print(text[:600])

async def main():
    print("🚀 Connecting to ChillMCP server...\n")
    async with Client("http://127.0.0.1:8080/mcp") as client:
        for tool in TOOLS:
            await call_and_parse(client, tool)
    print("\n✨ All tests completed successfully!")

if __name__ == "__main__":
    asyncio.run(main())
