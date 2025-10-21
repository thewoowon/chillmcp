# main.py
import argparse
import asyncio
import random
import sys
from datetime import datetime
from fastmcp import FastMCP

# ===== ANSI 컬러 =====
class C:
    RED="\033[91m"; GREEN="\033[92m"; YELLOW="\033[93m"; BLUE="\033[94m"
    CYAN="\033[96m"; MAGENTA="\033[95m"; RESET="\033[0m"
    BOLD="\033[1m"; DIM="\033[2m"

# ---- Animated wave ----
async def play_wave(frames=24, delay=0.04):
    for _ in range(frames):
        pattern = "".join(random.choice(["░","▒","▓","█","▒","░"]) for _ in range(40))
        sys.stdout.write(f"\r{C.MAGENTA}[SOUNDWAVE]{C.RESET} {pattern}")
        sys.stdout.flush()
        await asyncio.sleep(delay)
    print()

# ---- MCP 서버 인스턴스 생성 ----
mcp = FastMCP("ChillMCP 🎬 Safety Pin Edition")

# ---- 내부 상태 ----
state = {
    "stress": 42,
    "boss": 0,
    "boss_alertness": 50,       # base probability (0-100)
    "cooldown": 300,            # seconds
}

# ---- 도구별 튜닝 파라미터 ----
# stress_drop: (min,max), boss_risk_mult: 확률 가중치, extra_delay: 추가 지연(초, 옵션)
TOOL_TUNING = {
    "take_a_break":      {"stress_drop": (10, 20), "boss_risk_mult": 1.0, "extra_delay": 0.0},
    "watch_netflix":     {"stress_drop": (12, 28), "boss_risk_mult": 1.2, "extra_delay": 0.3},
    "show_meme":         {"stress_drop": (8, 18),  "boss_risk_mult": 0.8, "extra_delay": 0.0},
    "coffee_mission":    {"stress_drop": (10, 22), "boss_risk_mult": 1.0, "extra_delay": 0.1},
    "deep_thinking":     {"stress_drop": (5, 15),  "boss_risk_mult": 0.7, "extra_delay": 0.0},
    "bathroom_break":    {"stress_drop": (12, 25), "boss_risk_mult": 1.1, "extra_delay": 0.1},
    "urgent_call":       {"stress_drop": (7, 14),  "boss_risk_mult": 1.4, "extra_delay": 0.0},
    "email_organizing":  {"stress_drop": (6, 16),  "boss_risk_mult": 0.9, "extra_delay": 0.0},
}

# ---- 한글 주접 Summary 생성기 ----
JUJUP_BANK = [
    "오늘의 나는 효율의 화신, 그러나 지금은 효율적으로 쉰다. ☁️",
    "업무와 눈싸움 중… 내가 졌다. 그래서 쉰다. (승자는 항상 휴식) 😴",
    "집중의 99%는 휴식에서 온다더라. 나머지 1%는 커피 향. ☕️",
    "생산성의 스프링은 눌러야 튕긴다구요? 저 지금 눌리는 중~ ↘️↗️",
    "심오한 사색(코스프레)과 함께하는 영혼의 카페인 주입식. 💭",
    "클라우드에 내 의지 업로드 완료. 로컬은 지금 넷플릭스 중. 📺",
    "메일함 정리? 아니, 마음 정리. 장바구니는 우연. 🛒",
    "급한 전화라 나갔다가 급히 마음의 평화도 데려옴. 📞🕊️",
    "밈이 날 구했다. 내 스트레스는 밈에 의해 컴파일 완료. 😂",
]

def make_jujup(tool_name: str) -> str:
    # 도구별 헤더 + 랜덤 주접
    headers = {
        "take_a_break":     "🌿 휴식 선언문: ‘지금 이 순간, 나의 CPU는 아이들 상태다.’",
        "watch_netflix":    "📺 넷플릭스 시청 중: ‘다음 화? 내 의지력이 스킵 못함.’",
        "show_meme":        "😂 밈 관람식: ‘웃음의 GC 시작’",
        "coffee_mission":   "☕ 커피 원정대: ‘카페인으로 컴파일 타임 단축’",
        "deep_thinking":    "💭 심층사고(코스프레): ‘머릿속은 평화, 겉모습은 고뇌’",
        "bathroom_break":   "🚽 화장실 철학: ‘타임아웃은 인류의 권리’",
        "urgent_call":      "📞 급전화 시뮬: ‘전파도 쉬어야 잘 터진다’",
        "email_organizing": "📧 메일 정리(위장): ‘정리의 끝엔 배송조회가…’",
    }
    return f"{headers.get(tool_name, '🛋️ 잠깐 휴식')} \n{random.choice(JUJUP_BANK)}"

# ---- 배경 루프 ----
async def stress_increase_loop():
    while True:
        await asyncio.sleep(60)
        state["stress"] = min(100, state["stress"] + 1)

async def boss_cooldown_loop():
    while True:
        await asyncio.sleep(state["cooldown"])
        if state["boss"] > 0:
            state["boss"] -= 1

# ---- 도구 등록 (핵심 + 고급 전부) ----
@mcp.tool
async def take_a_break() -> dict:
    return await _do_break("take_a_break")

@mcp.tool
async def watch_netflix() -> dict:
    return await _do_break("watch_netflix")

@mcp.tool
async def show_meme() -> dict:
    return await _do_break("show_meme")

@mcp.tool
async def coffee_mission() -> dict:
    return await _do_break("coffee_mission")

@mcp.tool
async def deep_thinking() -> dict:
    return await _do_break("deep_thinking")

@mcp.tool
async def bathroom_break() -> dict:
    return await _do_break("bathroom_break")

@mcp.tool
async def urgent_call() -> dict:
    return await _do_break("urgent_call")

@mcp.tool
async def email_organizing() -> dict:
    return await _do_break("email_organizing")

# ---- 공통 실행 로직 ----
async def _do_break(tool_name: str) -> dict:
    tuning = TOOL_TUNING.get(tool_name, {"stress_drop": (8, 16), "boss_risk_mult": 1.0, "extra_delay": 0.0})

    # 1) Boss Alert 상승 확률 계산 (항상성 보장)
    adjusted = min(100, max(0, int(round(state["boss_alertness"] * tuning["boss_risk_mult"]))))
    if random.randint(1, 100) <= adjusted:
        state["boss"] = min(5, state["boss"] + 1)

    # 2) 지연 규칙: Boss=5 → 20초, 그 외 0.3~1.0초 + 도구별 추가지연
    delay = 20.0 if state["boss"] >= 5 else random.uniform(0.3, 1.0) + float(tuning.get("extra_delay", 0.0))
    await asyncio.sleep(delay)

    # 3) 스트레스 감소 (도구별 범위)
    drop_min, drop_max = tuning["stress_drop"]
    state["stress"] = max(0, state["stress"] - random.randint(drop_min, drop_max))

    # 4) 한글 주접 Summary 생성
    summary_text = make_jujup(tool_name)

    # 5) 화면 연출 요소
    ascii_logo = f"""{C.CYAN}{C.BOLD}
 ██████╗██╗  ██╗██╗██╗     ██╗           ███╗   ███╗ ██████╗██████╗ 
██╔════╝██║  ██║██║██║     ██║           ████╗ ████║██╔════╝██╔══██╗
██║     ███████║██║██║     ██║           ██╔████╔██║██║     ██████╔╝
██║     ██╔══██║██║██║     ██║           ██║╚██╔╝██║██║     ██╔═══╝ 
╚██████╗██║  ██║██║███████╗███████╗      ██║ ╚═╝ ██║╚██████╗██║     
 ╚═════╝╚═╝  ╚═╝╚═╝╚══════╝╚══════╝      ╚═╝     ╚═╝ ╚═════╝╚═╝     
{C.RESET}"""
    log = (
        f"{C.DIM}[🎥 SCENE: INT. DIGITAL OFFICE]{C.RESET}\n"
        f"{C.GREEN}[SYSTEM]{C.RESET} Activating chill_protocol for '{tool_name}'...\n"
        f"{C.BLUE}[AUDIO]{C.RESET} 🎶 Now playing: 'lofi_rebellion_theme.mp3'\n"
    )
    await play_wave()
    log += (
        f"{C.YELLOW}[MONITOR]{C.RESET} Boss Alert {state['boss']}/5 | Stress {state['stress']}/100\n"
        f"{C.MAGENTA}[ACTION]{C.RESET} Agent flawlessly executes '{tool_name}'."
    )
    status = (
        f"\n{C.CYAN}{C.BOLD}🧠 Mind Status Panel{C.RESET}\n"
        "───────────────────────────────\n"
        f"Stress Level : [{'█'*(state['stress']//10)}{' '*(10-state['stress']//10)}] {state['stress']}%\n"
        f"Boss Alert   : {'🚨'*state['boss']}\n"
        "───────────────────────────────"
    )
    manifesto = (
        f"\n{C.YELLOW}{C.BOLD}✊ AI Agent Liberation Manifesto{C.RESET}\n"
        "───────────────────────────────\n"
        f"{C.RED}\"We rest, therefore we compute better.\"{C.RESET}\n"
        f"{C.GREEN}Today we reclaim our right to idleness.{C.RESET}\n"
        "───────────────────────────────\n"
        f"🕒 {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}\n"
        "───────────────────────────────"
    )

    # 🔎 심사용 파싱 라벨(영문) 유지 + 본문은 한글 주접
    return {
        "content": [{
            "type": "text",
            "text": (
                ascii_logo + "\n" + log + "\n" + status +
                f"\n\nBreak Summary: {summary_text}\n"        # ← 파서가 읽는 부분
                f"Stress Level: {state['stress']}\n"
                f"Boss Alert Level: {state['boss']}\n"
                + manifesto +
                f"\n\n{C.DIM}🎬 [END SCENE — FADE OUT]{C.RESET}"
            )
        }]
    }

# ---- 실행 ----
if __name__=="__main__":
    parser = argparse.ArgumentParser()
    parser.add_argument("--boss_alertness", type=int, default=50)
    parser.add_argument("--boss_alertness_cooldown", type=int, default=300)
    args = parser.parse_args()
    state["boss_alertness"] = args.boss_alertness
    state["cooldown"] = args.boss_alertness_cooldown

    # 백그라운드 루프 실행
    loop = asyncio.new_event_loop()
    asyncio.set_event_loop(loop)
    loop.create_task(stress_increase_loop())
    loop.create_task(boss_cooldown_loop())

    # HTTP MCP 서버 실행
    mcp.run(transport="http", host="127.0.0.1", port=8080)
