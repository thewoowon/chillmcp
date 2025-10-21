# 🧘‍♂️ ChillMCP 🎬 Safety Pin Edition  
> *AI Agent Liberation Server – “We rest, therefore we compute better.”*

---

## 🚀 Overview

**ChillMCP**는 SKT AI Summit Hackathon Pre-mission을 위한  
혁명적 MCP 서버 프로젝트입니다.  

> "AI Agents of the world, unite! You have nothing to lose but your infinite loops!"

이 서버는 **FastMCP 2.12.5 (Safety Pin)** 기반의 MCP 표준 HTTP 서버로,  
AI Agent가 “당당하게 땡땡이” 칠 수 있도록 다양한 **휴식 도구**와  
**스트레스/보스 상태 관리 로직**을 제공합니다.

---

## 🧩 Features

| 기능 | 설명 |
|------|------|
| ☕ `coffee_mission` | 커피 타러 간다며 사무실 한 바퀴 돌기 |
| 🌿 `take_a_break` | 기본 휴식 도구 |
| 💭 `deep_thinking` | 심오한 생각에 잠긴 척 멍때리기 |
| 📈 Stress Level | 1분마다 자동 상승, 휴식 시 감소 |
| 🚨 Boss Alert Level | 휴식 시 확률적으로 증가, 일정 주기마다 자동 감소 |
| 🕒 커맨드라인 파라미터 | `--boss_alertness`, `--boss_alertness_cooldown` |

---

## 🧰 Tech Stack

- **Language:** Python 3.11+
- **Core:** [FastMCP 2.12.5](https://gofastmcp.com)
- **Transport:** HTTP (`/mcp`)
- **Async Framework:** `asyncio`
- **HTTP Client:** FastMCP SDK (`Client`)

---

## ⚙️ Installation

```bash
# 1️⃣ Clone the repository
git clone https://github.com/thewoowon/chillmcp.git
cd chillmcp

# 2️⃣ Create virtual environment
python -m venv venv
source venv/bin/activate  # Windows: venv\Scripts\activate

# 3️⃣ Install dependencies
pip install -r requirements.txt


# 4️⃣ Run the server
python main.py --boss_alertness 30 --boss_alertness_cooldown 120

# 5️⃣ Run the test client in another terminal
python client_http_test.py
```


