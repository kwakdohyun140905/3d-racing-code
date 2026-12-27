import datetime, hashlib, json, math, os, random, threading, time, turtle

try:
    import winsound

    HAS_SOUND = True
except ImportError:
    HAS_SOUND = False

sound_on = True

def play_sfx(kind):
    if not HAS_SOUND or not sound_on:
        return

    def _run():
        try:
            if kind == "jump":
                winsound.Beep(520, 50)
            elif kind == "coin":
                winsound.Beep(980, 35)
                winsound.Beep(1320, 60)
            elif kind == "boost":
                for f in (400, 600, 850, 1150):
                    winsound.Beep(f, 30)
            elif kind == "shield":
                winsound.Beep(700, 45)
                winsound.Beep(900, 60)
            elif kind == "laser":
                winsound.Beep(1400, 35)
                winsound.Beep(800, 35)
            elif kind == "buy":
                for f in (600, 800, 1200):
                    winsound.Beep(f, 50)
            elif kind == "boss":
                for f in (250, 180, 250, 150):
                    winsound.Beep(f, 80)
            elif kind == "err":
                winsound.Beep(200, 100)
            elif kind == "smash":
                winsound.Beep(220, 80)
            elif kind == "crash":
                for f in (280, 190, 120, 75):
                    winsound.Beep(f, 95)
        except Exception:
            pass

    threading.Thread(target=_run, daemon=True).start()

SAVE_FILE = "racer_accounts.json"

def hash_pw(pw):
    return hashlib.sha256(pw.encode("utf-8")).hexdigest()

def load_all_accounts():
    if os.path.exists(SAVE_FILE):
        try:
            with open(SAVE_FILE, "r", encoding="utf-8") as f:
                return json.load(f)
        except Exception:
            return {}
    return {}

def save_user_data():
    if not current_user:
        return
    accounts[current_user] = {
        "pw": user_pw_hash,
        "coins": coins,
        "gems": gems,
        "high_score": high_score,
        "rank_score": rank_score,
        "owned_v": list(owned_v),
        "owned_c": list(owned_c),
        "owned_w": list(owned_w),
        "sel_v": sel_v,
        "sel_c": sel_c,
        "sel_w": sel_w,
        "theme_idx": theme_idx,
        "sound_on": sound_on,
        "parts": parts,
        "crates": crates,
        "att_days": att_days,
        "last_login": last_login,
        "att_claimed_today": att_claimed_today,
        "is_comeback": is_comeback,
        "comeback_days": comeback_days,
        "missions": missions,
    }
    try:
        with open(SAVE_FILE, "w", encoding="utf-8") as f:
            json.dump(accounts, f, ensure_ascii=False, indent=2)
    except Exception:
        pass

def get_top5(key_name="high_score"):
    arr = [
        (u, d.get(key_name, 0))
        for u, d in accounts.items()
        if isinstance(d, dict)
    ]
    arr.sort(key=lambda x: x[1], reverse=True)
    return arr[:5]

screen = turtle.Screen()
screen.title("3D Turtle Racer - Boss, Missions & Attendance")
screen.setup(600, 600)
screen.tracer(0)

t = turtle.Turtle()
t.speed(0)
t.hideturtle()

accounts = load_all_accounts()
current_user, user_pw_hash = "", ""
today_str = datetime.date.today().isoformat()

while not current_user:
    uid = screen.textinput("로그인 / 계정 생성", "아이디를 입력하세요:")
    if not uid:
        continue
    uid = uid.strip()
    if uid in accounts:
        pw = screen.textinput(
            "로그인", f"[{uid}] 계정의 비밀번호를 입력하세요:"
        )
        if pw and hash_pw(pw) == accounts[uid]["pw"]:
            current_user = uid
            user_pw_hash = accounts[uid]["pw"]
        else:
            play_sfx("err")
            screen.textinput(
                "오류", "비밀번호가 틀렸습니다. [확인]을 누르면 다시 시도합니다."
            )
    else:
        pw = screen.textinput(
            "새 계정 생성", f"[{uid}] 신규 계정의 비밀번호를 설정하세요:"
        )
        if pw:
            current_user = uid
            user_pw_hash = hash_pw(pw)
            accounts[current_user] = {
                "pw": user_pw_hash,
                "coins": 150,
                "gems": 10,
                "high_score": 0,
                "rank_score": 0,
                "owned_v": ["car"],
                "owned_c": ["skyblue"],
                "owned_w": ["none"],
                "sel_v": 0,
                "sel_c": 0,
                "sel_w": 0,
                "theme_idx": 0,
                "sound_on": True,
                "parts": {"engine": 1, "nitro": 1, "magnet": 1},
                "crates": [],
                "att_days": 0,
                "last_login": "",
                "att_claimed_today": False,
                "is_comeback": False,
                "comeback_days": 0,
                "missions": {
                    "drift": 0,
                    "coins": 0,
                    "boss": 0,
                    "claimed": [],
                },
            }
            play_sfx("buy")

ud = accounts[current_user]
coins = ud.get("coins", 150)
gems = ud.get("gems", 10)
high_score = ud.get("high_score", 0)
rank_score = ud.get("rank_score", 0)
owned_v = set(ud.get("owned_v", ["car"]))
owned_c = set(ud.get("owned_c", ["skyblue"]))
owned_w = set(ud.get("owned_w", ["none"]))
sel_v = ud.get("sel_v", 0)
sel_c = ud.get("sel_c", 0)
sel_w = ud.get("sel_w", 0)
theme_idx = ud.get("theme_idx", 0)
sound_on = ud.get("sound_on", True)
parts = ud.get("parts", {"engine": 1, "nitro": 1, "magnet": 1})
crates = ud.get("crates", [])
att_days = ud.get("att_days", 0)
last_login = ud.get("last_login", "")
att_claimed_today = ud.get("att_claimed_today", False)
is_comeback = ud.get("is_comeback", False)
comeback_days = ud.get("comeback_days", 0)
missions = ud.get(
    "missions", {"drift": 0, "coins": 0, "boss": 0, "claimed": []}
)

if last_login != today_str:
    if last_login:
        try:
            d1 = datetime.date.fromisoformat(last_login)
            d2 = datetime.date.fromisoformat(today_str)
            if (d2 - d1).days >= 7:
                is_comeback = True
                comeback_days = 0
        except Exception:
            pass
    last_login = today_str
    att_claimed_today = False
    missions = {"drift": 0, "coins": 0, "boss": 0, "claimed": []}

save_user_data()
THEMES = [
    {"name": "기본 다크", "bg": "#08080c", "road": "#e6e6e6", "line": "#666666", "bldg": "#1c3b57", "ui": "#ffffff", "sub": "#cccccc"},
    {"name": "눈보호 세피아", "bg": "#1e1a14", "road": "#d8cbb8", "line": "#7a6f5d", "bldg": "#4a3f30", "ui": "#f2e6d0", "sub": "#c4b69c"},
    {"name": "미드나잇 블루", "bg": "#0b1526", "road": "#a8c6fa", "line": "#3b5984", "bldg": "#162d4d", "ui": "#dce8ff", "sub": "#8aa8d6"},
]

MODES = [
    ("normal", "일반 모드"),
    ("rank", "랭크 경쟁 모드"),
    ("heist", "도주 추격전(경찰차 불가)"),
]
mode_idx = 0
cam_idx = 0
CAM_NAMES = ["3인칭 기본", "1인칭 보닛", "하이 탑뷰"]

keys = {"a": False, "d": False, "shift": False}
running = True
paused = False
state = "lobby"
sub_popup = "att" if not att_claimed_today else "none"
popup_msg = ""

score, enemy_speed = 0, 12
player_x, player_y = 0, -35
jump_vel, is_jumping = 0, False
nitro_fuel = 100.0
boost_timer, magnet_timer, shield_hits = 0, 0, 0
shake_timer, lobby_angle, frame_tick, cutscene_tick = 0, 0.0, 0, 0
heist_level = 1
boss_data = None
next_boss_score = 300
drift_frames = 0
run_reward_summary = ""

VEHICLES = [
    ("car", "스포츠카", 0),
    ("police", "경찰차(경광등)", 150),
    ("truck", "대형 트럭", 220),
    ("f1", "F1 레이싱카", 350),
]
COLORS = [
    ("skyblue", "스카이블루", 0),
    ("white", "퓨어화이트", 40),
    ("gold", "로열골드", 60),
    ("lime", "네온라임", 80),
    ("hotpink", "핫핑크", 100),
    ("crimson", "크림슨레드", 120),
]
WRAPS = [
    ("none", "래핑 없음", 0),
    ("stripe", "레이싱 스트라이프", 80),
    ("checker", "체커기 에디션", 120),
    ("neon", "사이버 네온", 160),
    ("bolt", "썬더 볼트", 200),
    ("flame", "플레임 에디션", 250),
    ("holo", "한정판 홀로그램(7일출석)", 9999),
]

ATT_REWARDS = [
    ("1일차", "100 코인 + 부스터", 100, 0, None),
    ("2일차", "150 코인 + 쉴드", 150, 0, None),
    ("3일차", "희귀 부품 상자 1개", 0, 0, "crate"),
    ("4일차", "250 코인 + 5 보석", 250, 5, None),
    ("5일차", "350 코인 + 8 보석", 350, 8, None),
    ("6일차", "500 코인 + 12 보석", 500, 12, None),
    ("7일차", "한정판 홀로그램 래핑!", 300, 15, "holo"),
]

MISSION_DEFS = [
    ("drift", "니트로 드리프트 5회", 5, 120, 2),
    ("coins", "코인 아이템 10개 획득", 10, 150, 3),
    ("boss", "도주 모드 보스 1회 격파", 1, 300, 5),
]

enemies, items, road_lines, scenery, particles, projectiles = [], [], [], [], [], []
lanes = [-90, 0, 90]

def make_enemy(z_pos):
    m_id = MODES[mode_idx][0]
    if m_id == "heist":
        return [random.choice(lanes), -35, z_pos, "white", "police", "none"]
    r = random.random()
    if r < 0.22:
        return [random.choice(lanes), -35, z_pos, "purple", "truck", "none"]
    elif r < 0.38:
        return [random.choice(lanes), -35, z_pos, "white", "police", "none"]
    return [random.choice(lanes), -35, z_pos, random.choice(["red", "orange", "coral"]), "car", random.choice(["none", "stripe"])]

def make_item(z_pos):
    r = random.random()
    if r < 0.12: kind = "boost"
    elif r < 0.22: kind = "magnet"
    elif r < 0.32: kind = "shield"
    elif r < 0.68: kind = "bronze"
    elif r < 0.90: kind = "silver"
    else: kind = "gold"
    return [random.choice(lanes), -25, z_pos, kind]

def init_race_entities():
    global player_x, player_y, jump_vel, is_jumping, score, enemy_speed
    global nitro_fuel, boost_timer, magnet_timer, shield_hits, shake_timer, heist_level, paused
    global boss_data, next_boss_score, drift_frames
    global enemies, items, road_lines, scenery, particles, projectiles
    m_id = MODES[mode_idx][0]
    player_x, player_y, jump_vel, is_jumping = 0, -35, 0, False
    score = 0
    base_spd = (16 if m_id == "rank" else 12) + (parts["engine"] - 1) * 1.2
    enemy_speed = base_spd
    nitro_fuel = 100.0
    boost_timer, magnet_timer, shield_hits, shake_timer = 0, 0, 0, 0
    heist_level, paused, boss_data, next_boss_score, drift_frames = 1, False, None, 300, 0
    particles, projectiles = [], []
    enemies = [make_enemy(800), make_enemy(1200)]
    items = [make_item(600), make_item(1000)]
    road_lines = [150, 300, 450, 600, 750]
    scenery = []
    for z in range(150, 950, 160):
        scenery.extend([
            ["lamp", -175, z, 0], ["lamp", 175, z, 0],
            ["building", -280, z + 40, random.randint(120, 240)],
            ["building", 280, z + 40, random.randint(120, 240)]
        ])
def start_game():
    global state, cutscene_tick, sub_popup
    v_id, c_id, w_id = VEHICLES[sel_v][0], COLORS[sel_c][0], WRAPS[sel_w][0]
    m_id = MODES[mode_idx][0]
    if v_id not in owned_v or c_id not in owned_c or w_id not in owned_w:
        play_sfx("err")
        return
    if m_id == "heist" and v_id == "police":
        play_sfx("err")
        return
    sub_popup = "none"
    save_user_data()
    init_race_entities()
    if m_id == "heist":
        state, cutscene_tick = "cutscene", 0
    else:
        state = "play"

def finish_run(m_id):
    global state, high_score, rank_score, coins, gems, run_reward_summary
    state = "gameover"
    if m_id == "rank":
        rank_score = max(rank_score, score)
    else:
        high_score = max(high_score, score)
    dist_c = max(10, score // 8)
    dist_g = 2 if score >= 250 else (1 if score >= 100 else 0)
    coins += dist_c
    gems += dist_g
    crate_txt = ""
    if score >= 120 and len(crates) < 3:
        crates.append(time.time() + 15)
        crate_txt = " + [희귀 부품 상자 1개]"
    run_reward_summary = f"주행 보상: +{dist_c} C, +{dist_g} 보석{crate_txt}"
    save_user_data()

def claim_attendance(mult=1):
    global att_claimed_today, att_days, comeback_days, is_comeback, coins, gems, popup_msg
    if att_claimed_today:
        play_sfx("err")
        return
    day_idx = att_days % 7
    _, desc, c_add, g_add, extra = ATT_REWARDS[day_idx]
    if is_comeback:
        c_add += 200
        g_add += 5
        comeback_days += 1
        if comeback_days >= 3:
            is_comeback = False
    coins += c_add * mult
    gems += g_add * mult
    if extra == "crate" and len(crates) < 3:
        crates.append(time.time() + 15)
    elif extra == "holo":
        owned_w.add("holo")
    att_days += 1
    att_claimed_today = True
    popup_msg = f"{day_idx+1}일차 출석 완료! (+{c_add*mult}C, +{g_add*mult}보석)"
    save_user_data()
    play_sfx("buy")

def open_first_crate(instant=False):
    global coins, gems, popup_msg
    if not crates:
        play_sfx("err")
        return
    rem = crates[0] - time.time()
    if rem > 0 and not instant:
        play_sfx("err")
        return
    if rem > 0 and instant:
        if gems < 2:
            play_sfx("err")
            return
        gems -= 2
    crates.pop(0)
    p_key = random.choice(["engine", "nitro", "magnet"])
    parts[p_key] = min(5, parts[p_key] + 1)
    bonus_c = random.randint(60, 140)
    coins += bonus_c
    p_names = {"engine": "엔진 출력", "nitro": "니트로 탱크", "magnet": "자석 코어"}
    popup_msg = f"상자 개봉! [{p_names[p_key]} Lv.{parts[p_key]}] + {bonus_c}C"
    save_user_data()
    play_sfx("buy")

def claim_missions():
    global coins, gems, popup_msg
    got = False
    for m_key, _, target, r_c, r_g in MISSION_DEFS:
        if m_key not in missions["claimed"] and missions.get(m_key, 0) >= target:
            missions["claimed"].append(m_key)
            coins += r_c
            gems += r_g
            got = True
    if got:
        popup_msg = "달성한 미션 보상을 모두 수령했습니다!"
        save_user_data()
        play_sfx("buy")
    else:
        play_sfx("err")

def spawn_explosion(cx, cy, cz, count=30):
    global shake_timer
    shake_timer = 16
    for _ in range(count):
        particles.append([cx, cy, cz, random.uniform(-12, 12), random.uniform(4, 18), random.uniform(-10, 10), random.choice(["yellow", "orange", "red", "white", "skyblue"])])

def set_key(k, val):
    keys[k] = val

def on_space():
    global jump_vel, is_jumping, coins, sub_popup, paused, popup_msg
    if sub_popup != "none" or paused:
        sub_popup, paused, popup_msg = "none", False, ""
        return
    if state == "lobby":
        v_id, _, v_p = VEHICLES[sel_v]
        c_id, _, c_p = COLORS[sel_c]
        w_id, _, w_p = WRAPS[sel_w]
        need = (v_p if v_id not in owned_v else 0) + (c_p if c_id not in owned_c else 0) + (w_p if w_id not in owned_w else 0)
        if need > 0:
            if coins >= need and w_id != "holo":
                coins -= need
                owned_v.add(v_id)
                owned_c.add(c_id)
                owned_w.add(w_id)
                save_user_data()
                play_sfx("buy")
            else:
                play_sfx("err")
        else:
            save_user_data()
            start_game()
    elif state == "play" and not is_jumping and VEHICLES[sel_v][0] != "truck":
        jump_vel, is_jumping = (16.5 if VEHICLES[sel_v][0] == "f1" else 15), True
        play_sfx("jump")

def next_v():
    global sel_v
    if state == "lobby" and sub_popup == "none":
        sel_v = (sel_v + 1) % len(VEHICLES)

def next_c():
    global sel_c
    if state == "lobby" and sub_popup == "none":
        sel_c = (sel_c + 1) % len(COLORS)

def next_w():
    global sel_w
    if state == "lobby" and sub_popup == "none":
        sel_w = (sel_w + 1) % len(WRAPS)

def next_mode():
    global mode_idx
    if state == "lobby" and sub_popup == "none":
        mode_idx = (mode_idx + 1) % len(MODES)

def set_popup(name):
    global sub_popup, paused, popup_msg
    if state in ("lobby", "play"):
        popup_msg = ""
        if sub_popup == name:
            sub_popup, paused = "none", False
        else:
            sub_popup, paused = name, (state == "play")

def toggle_pause():
    global paused, sub_popup
    if state == "play":
        if paused:
            paused, sub_popup = False, "none"
        else:
            paused = True

def cycle_theme():
    global theme_idx
    if sub_popup == "sys":
        theme_idx = (theme_idx + 1) % len(THEMES)
        screen.bgcolor(THEMES[theme_idx]["bg"])
        save_user_data()

def toggle_sound():
    global sound_on
    if sub_popup == "sys":
        sound_on = not sound_on
        save_user_data()

def cycle_cam():
    global cam_idx
    if state == "play" and not paused:
        cam_idx = (cam_idx + 1) % len(CAM_NAMES)

def to_lobby():
    global state, sub_popup, paused
    if state == "gameover" or paused:
        save_user_data()
        state, sub_popup, paused = "lobby", "none", False

def quit_game():
    global running
    save_user_data()
    running = False

screen.bgcolor(THEMES[theme_idx]["bg"])
screen.listen()
for k in ["a", "A", "Left"]:
    screen.onkeypress(lambda: set_key("a", True), k)
    screen.onkeyrelease(lambda: set_key("a", False), k)
for k in ["d", "D", "Right"]:
    screen.onkeypress(lambda: set_key("d", True), k)
    screen.onkeyrelease(lambda: set_key("d", False), k)
for k in ["Shift_L", "Shift_R"]:
    screen.onkeypress(lambda: set_key("shift", True), k)
    screen.onkeyrelease(lambda: set_key("shift", False), k)

screen.onkeypress(on_space, "space")
screen.onkeypress(on_space, "Return")
screen.onkeypress(next_v, "1")
screen.onkeypress(next_c, "2")
screen.onkeypress(next_w, "3")
screen.onkeypress(next_mode, "4")
for k in ["t", "T"]:
    screen.onkeypress(lambda: set_popup("rank"), k)
for k in ["s", "S"]:
    screen.onkeypress(lambda: set_popup("sys"), k)
for k in ["q", "Q"]:
    screen.onkeypress(lambda: set_popup("att"), k)
for k in ["g", "G"]:
    screen.onkeypress(lambda: set_popup("crate"), k)
for k in ["j", "J"]:
    screen.onkeypress(lambda: set_popup("mission"), k)
for k in ["p", "P"]:
    screen.onkeypress(toggle_pause, k)
for k in ["e", "E"]:
    screen.onkeypress(lambda: claim_attendance(1) if sub_popup == "att" else (open_first_crate(False) if sub_popup == "crate" else (claim_missions() if sub_popup == "mission" else None)), k)
for k in ["x", "X"]:
    screen.onkeypress(lambda: claim_attendance(2) if sub_popup == "att" else (open_first_crate(True) if sub_popup == "crate" else None), k)
for k in ["b", "B"]:
    screen.onkeypress(cycle_theme, k)
for k in ["m", "M"]:
    screen.onkeypress(toggle_sound, k)
for k in ["c", "C"]:
    screen.onkeypress(cycle_cam, k)
for k in ["r", "R"]:
    screen.onkeypress(to_lobby, k)
screen.onkeypress(quit_game, "Escape")

def project(x3d, y3d, z3d):
    if state == "play":
        if cam_idx == 1:
            x3d -= player_x * 0.85
            y3d -= player_y + 38
            z3d -= 55
        elif cam_idx == 2:
            y3d -= 95
            z3d += 60
    z3d = max(1, z3d)
    sx, sy = (x3d * 400) / z3d, (y3d * 400) / z3d
    if state == "play" and cam_idx == 2:
        sy -= z3d * 0.14
    if shake_timer > 0 and not paused:
        sx += random.randint(-shake_timer, shake_timer)
        sy += random.randint(-shake_timer, shake_timer)
    return sx, sy

def rot_y(px, pz, cx, cz, ang):
    if ang == 0:
        return px, pz
    dx, dz = px - cx, pz - cz
    ca, sa = math.cos(ang), math.sin(ang)
    return cx + dx * ca - dz * sa, cz + dx * sa + dz * ca
def draw_cuboid(cx, cy, cz, w, h, d, color_name, pen_size=2, ang=0, pivot=(0, 0)):
    pts = []
    for dz in (-1, 1):
        for dy in (1, -1):
            for dx in (-1, 1):
                rx, rz = rot_y(cx + dx * w, cz + dz * d, pivot[0], pivot[1], ang)
                pts.append(project(rx, cy + dy * h, rz))
    edges = [(0,1),(1,3),(3,2),(2,0),(4,5),(5,7),(7,6),(6,4),(0,4),(1,5),(2,6),(3,7)]
    t.pensize(pen_size); t.color(color_name)
    for a, b in edges:
        t.penup(); t.goto(pts[a]); t.pendown(); t.goto(pts[b])

def draw_wrap(cx, cy, cz, w, h, d, wrap, ang, pv):
    if wrap == "stripe":
        draw_cuboid(cx - w*0.25, cy + h + 0.5, cz, w*0.12, 0.3, d, "white", 2, ang, pv)
        draw_cuboid(cx + w*0.25, cy + h + 0.5, cz, w*0.12, 0.3, d, "white", 2, ang, pv)
    elif wrap == "checker":
        for i, fz in enumerate((-d*0.6, 0, d*0.6)):
            draw_cuboid(cx - w*0.3 if i % 2 == 0 else cx + w*0.3, cy + h + 0.5, cz + fz, w*0.25, 0.3, d*0.22, "white", 2, ang, pv)
    elif wrap == "neon":
        draw_cuboid(cx, cy, cz, w + 0.8, h + 0.8, d + 0.8, "cyan", 1, ang, pv)
        draw_cuboid(cx, cy - h + 1, cz, w + 1, 0.8, d + 1, "magenta", 2, ang, pv)
    elif wrap == "bolt":
        draw_cuboid(cx - w*0.2, cy + h + 0.6, cz + d*0.25, w*0.15, 0.3, d*0.35, "yellow", 2, ang, pv)
        draw_cuboid(cx + w*0.2, cy + h + 0.6, cz - d*0.25, w*0.15, 0.3, d*0.35, "yellow", 2, ang, pv)
    elif wrap == "flame":
        for fz, fc in [(d*0.5, "yellow"), (0, "orange"), (-d*0.5, "red")]:
            draw_cuboid(cx, cy + 1, cz + fz, w + 0.6, h*0.5, d*0.2, fc, 2, ang, pv)
    elif wrap == "holo":
        hc = ["cyan", "magenta", "yellow", "lime"][(frame_tick // 4) % 4]
        draw_cuboid(cx, cy, cz, w + 1.2, h + 1.2, d + 1.2, hc, 2, ang, pv)
        draw_cuboid(cx, cy + h + 0.8, cz, w * 0.4, 0.4, d * 0.9, "white", 2, ang, pv)

def draw_3d_vehicle(cx, cy, cz, color_name, v_type="car", wrap="none", is_player=True, ang=0):
    pv = (cx, cz)
    if v_type == "truck":
        draw_cuboid(cx, cy - 3, cz, 22, 5, 52, "gray", 2, ang, pv)
        cab_z = cz + 38 if is_player else cz - 38
        cargo_z = cz - 10 if is_player else cz + 10
        draw_cuboid(cx, cy + 16, cargo_z, 22, 16, 40, color_name, 2, ang, pv)
        draw_cuboid(cx, cy + 10, cab_z, 20, 11, 12, "white", 2, ang, pv)
        draw_wrap(cx, cy + 16, cargo_z, 22, 16, 40, wrap, ang, pv)
        for wx, wz in [(-23,-38),(23,-38),(-23,15),(23,15),(-23,38),(23,38)]:
            draw_cuboid(cx + wx, cy - 8, cz + wz, 3, 6, 8, "darkgray", 1, ang, pv)
        for lx in (-14, 14):
            draw_cuboid(cx + lx, cy + 2, cz - 51, 4, 3, 1, "red" if is_player else "yellow", 2, ang, pv)
    elif v_type == "f1":
        draw_cuboid(cx, cy - 3, cz, 11, 4, 42, color_name, 2, ang, pv)
        nose_z = cz + 36 if is_player else cz - 36
        wing_z = cz - 36 if is_player else cz + 36
        draw_cuboid(cx, cy - 5, nose_z, 22, 2, 7, "white", 2, ang, pv)
        draw_cuboid(cx, cy + 9, wing_z, 21, 3, 6, color_name, 2, ang, pv)
        draw_cuboid(cx, cy + 4, cz, 7, 4, 11, "darkgray", 2, ang, pv)
        draw_wrap(cx, cy - 3, cz, 11, 4, 42, wrap, ang, pv)
        for wx, wz in [(-18,-26),(18,-26),(-19,26),(19,26)]:
            draw_cuboid(cx + wx, cy - 5, cz + wz, 4.5, 5.5, 8, "gray", 2, ang, pv)
        for lx in (-8, 8):
            draw_cuboid(cx + lx, cy - 2, cz - 42, 3, 2, 1, "red" if is_player else "yellow", 2, ang, pv)
    else:
        draw_cuboid(cx, cy, cz, 20, 7, 34, color_name, 2, ang, pv)
        cab_z = cz + (-2 if is_player else 2)
        draw_cuboid(cx, cy + 12, cab_z, 15, 6, 18, color_name, 2, ang, pv)
        draw_wrap(cx, cy, cz, 20, 7, 34, wrap, ang, pv)
        if v_type == "police":
            c1, c2 = ("red", "blue") if (frame_tick // 5) % 2 == 0 else ("blue", "red")
            draw_cuboid(cx - 6, cy + 19.5, cab_z, 5, 2, 3, c1, 2, ang, pv)
            draw_cuboid(cx + 6, cy + 19.5, cab_z, 5, 2, 3, c2, 2, ang, pv)
        for wx, wz in [(-21,-20),(21,-20),(-21,20),(21,20)]:
            draw_cuboid(cx + wx, cy - 6, cz + wz, 3, 5, 7, "gray", 1, ang, pv)
        for lx in (-13, 13):
            draw_cuboid(cx + lx, cy, cz - 35, 4, 2.5, 1, "red" if is_player else "yellow", 2, ang, pv)
    if is_player and shield_hits > 0 and state == "play":
        draw_cuboid(cx, cy + 6, cz, 27, 22, 46, "deepskyblue", 1, ang, pv)

def draw_boss_entity(b):
    b_type, bx, by, bz = b["type"], b["x"], b["y"], b["z"]
    c1, c2 = ("red", "blue") if (frame_tick // 4) % 2 == 0 else ("blue", "red")
    if b_type == "swat":
        draw_cuboid(bx, by + 12, bz, 56, 22, 48, "darkslategray", 2)
        draw_cuboid(bx, by + 38, bz, 28, 8, 24, "dimgray", 2)
        draw_cuboid(bx - 18, by + 48, bz, 8, 3, 4, c1, 2)
        draw_cuboid(bx + 18, by + 48, bz, 8, 3, 4, c2, 2)
        for lx in (-42, 42):
            draw_cuboid(bx + lx, by + 4, bz - 49, 8, 4, 1, "yellow", 2)
    else:
        draw_cuboid(bx, by, bz, 24, 12, 36, "navy", 2)
        draw_cuboid(bx, by + 2, bz + 48, 5, 5, 24, "royalblue", 2)
        draw_cuboid(bx - 14, by + 15, bz, 6, 2.5, 4, c1, 2)
        draw_cuboid(bx + 14, by + 15, bz, 6, 2.5, 4, c2, 2)
        rot_a = frame_tick * 0.45
        draw_cuboid(bx, by + 16, bz, 58, 1, 4, "lightgray", 2, rot_a, (bx, bz))
        draw_cuboid(bx, by + 16, bz, 4, 1, 58, "lightgray", 2, rot_a, (bx, bz))

def draw_round_coin(ix, iy, iz, col, inner_col):
    ang = frame_tick * 0.12
    r = 10
    pts_f, pts_b = [], []
    for i in range(12):
        a = i * (math.pi / 6)
        dx, dy = math.cos(a) * r, math.sin(a) * r
        rx_f, rz_f = rot_y(ix + dx, iz - 2, ix, iz, ang)
        rx_b, rz_b = rot_y(ix + dx, iz + 2, ix, iz, ang)
        pts_f.append(project(rx_f, iy + dy, rz_f))
        pts_b.append(project(rx_b, iy + dy, rz_b))
    t.pensize(2); t.color(col)
    for ring in (pts_f, pts_b):
        t.penup(); t.goto(ring[0]); t.pendown()
        for p in ring[1:] + [ring[0]]: t.goto(p)
    for i in range(0, 12, 3):
        t.penup(); t.goto(pts_f[i]); t.pendown(); t.goto(pts_b[i])
    t.color(inner_col)
    t.penup(); t.goto(project(ix, iy, iz)); t.dot(max(3, int(900 / max(1, iz))))

def draw_item(ix, iy, iz, kind):
    if kind == "bronze": draw_round_coin(ix, iy, iz, "peru", "sandybrown")
    elif kind == "silver": draw_round_coin(ix, iy, iz, "lightgray", "white")
    elif kind == "gold": draw_round_coin(ix, iy, iz, "gold", "lightyellow")
    elif kind == "boost":
        draw_cuboid(ix, iy, iz, 10, 10, 10, "cyan", 2)
        draw_cuboid(ix, iy, iz, 5, 5, 5, "white", 1)
    elif kind == "magnet":
        draw_cuboid(ix - 5, iy, iz, 3, 9, 4, "red", 2)
        draw_cuboid(ix + 5, iy, iz, 3, 9, 4, "dodgerblue", 2)
        draw_cuboid(ix, iy - 7, iz, 8, 2.5, 4, "white", 2)
    elif kind == "shield":
        draw_cuboid(ix, iy, iz, 11, 11, 4, "deepskyblue", 2)
        draw_cuboid(ix, iy, iz, 6, 6, 6, "aquamarine", 1)

def draw_scenery():
    th = THEMES[theme_idx]
    for kind, sx, sz, h in scenery:
        if kind == "lamp":
            t.pensize(2); t.color(th["line"])
            t.penup(); t.goto(project(sx, -50, sz)); t.pendown()
            t.goto(project(sx, 65, sz))
            t.goto(project(sx + (22 if sx < 0 else -22), 65, sz))
            t.color("lightyellow"); t.dot(max(2, int(600 / sz)))
        else:
            draw_cuboid(sx, -50 + h / 2, sz, 45, h / 2, 45, th["bldg"], 1)

def draw_road():
    th = THEMES[theme_idx]
    t.pensize(3); t.color("cyan" if boost_timer > 0 else th["road"])
    for x in (-150, 150):
        t.penup(); t.goto(project(x, -50, 100)); t.pendown(); t.goto(project(x, -50, 800))
    t.pensize(2); t.color(th["line"])
    for lx in (-50, 50):
        for z in road_lines:
            t.penup(); t.goto(project(lx, -50, z)); t.pendown(); t.goto(project(lx, -50, z + 50))

def update_particles():
    for p in particles:
        if not paused:
            p[0] += p[3]; p[1] += p[4]; p[2] += p[5]; p[4] -= 1.0
            if p[1] < -50: p[1], p[4] = -50, p[4] * -0.4
        if p[2] > 50: draw_cuboid(p[0], p[1], p[2], 3, 3, 3, p[6])

def draw_cutscene():
    global cutscene_tick, state
    cutscene_tick += 1
    draw_cuboid(0, 15, 260, 75, 65, 55, "gold", 2)
    draw_cuboid(0, -15, 200, 16, 22, 4, "darkgray", 2)
    t.penup(); t.goto(0, 175); t.color("gold"); t.write("BANK VAULT - HEIST!", align="center", font=("Arial", 20, "bold"))
    v_id, c_id, w_id = VEHICLES[sel_v][0], COLORS[sel_c][0], WRAPS[sel_w][0]
    if cutscene_tick < 40:
        bx, bz = -90 + cutscene_tick * 2.2, 185
        draw_cuboid(bx, -35, bz, 6, 12, 5, "white", 2)
        draw_cuboid(bx + 8, -32, bz, 5, 5, 5, "gold", 2)
        draw_3d_vehicle(15, -35, 165, c_id, v_id, w_id, True, 0.3)
        t.goto(0, -160); t.color("yellow"); t.write("금고에서 황금 자루 탈취 중...", align="center", font=("Arial", 14, "bold"))
    elif cutscene_tick < 75:
        t.goto(0, -160); t.color("cyan"); t.write("차량 탑승 완료! 비상 경보 발동!", align="center", font=("Arial", 14, "bold"))
        draw_3d_vehicle(15, -35, 165, c_id, v_id, w_id, True, 0.3)
        if cutscene_tick == 45: play_sfx("laser")
    else:
        pz = 340 - (cutscene_tick - 75) * 4.5
        draw_3d_vehicle(15, -35, 165, c_id, v_id, w_id, True, 0.1)
        draw_3d_vehicle(-45, -35, max(195, pz), "white", "police", "none", False, 0)
        draw_3d_vehicle(65, -35, max(210, pz + 15), "white", "police", "none", False, 0)
        t.goto(0, -160); t.color("red"); t.write("경찰차 출동! 전속력으로 도주하라!", align="center", font=("Arial", 15, "bold"))
    if cutscene_tick >= 115:
        state = "play"
def draw_popup_box(x1, y1, x2, y2):
    th = THEMES[theme_idx]
    t.penup()
    t.goto(x1, y1)
    t.color("cyan", th["bg"])
    t.pensize(2)
    t.begin_fill()
    t.pendown()
    t.goto(x2, y1)
    t.goto(x2, y2)
    t.goto(x1, y2)
    t.goto(x1, y1)
    t.end_fill()
    t.penup()

def draw_popups():
    th = THEMES[theme_idx]
    if sub_popup == "att":
        draw_popup_box(-265, -135, 265, 195)
        t.goto(0, 165)
        t.color("gold")
        title_txt = "★ 웰컴백 복귀 출석판 (+200C/5보석) ★" if is_comeback else "=== 7일 누적 출석 보상 ==="
        t.write(title_txt, align="center", font=("Arial", 14, "bold"))
        cur_d = att_days % 7
        for i, (d_str, desc, _, _, _) in enumerate(ATT_REWARDS):
            yy = 130 - i * 24
            mark = "[완료]" if i < cur_d or (i == cur_d and att_claimed_today) else ("▶[오늘]" if i == cur_d else "[대기]")
            col = "gray" if i < cur_d or (i == cur_d and att_claimed_today) else ("lime" if i == cur_d else th["ui"])
            t.goto(0, yy)
            t.color(col)
            t.write(f"{mark} {d_str}: {desc}", align="center", font=("Arial", 11, "bold" if i == cur_d else "normal"))
        if popup_msg:
            t.goto(0, -55)
            t.color("cyan")
            t.write(popup_msg, align="center", font=("Arial", 11, "bold"))
        t.goto(0, -85)
        if not att_claimed_today:
            t.color("yellow")
            t.write("[E] 일반 보상 받기   |   [X] 광고 보고 보상 2배 받기!", align="center", font=("Arial", 12, "bold"))
        else:
            t.color("lightgreen")
            t.write("오늘의 출석 보상을 수령했습니다!", align="center", font=("Arial", 12, "bold"))
        t.goto(0, -118)
        t.color(th["sub"])
        t.write("닫기: [Q] 또는 [SPACE]", align="center", font=("Arial", 10, "bold"))

    elif sub_popup == "crate":
        draw_popup_box(-255, -125, 255, 185)
        t.goto(0, 155)
        t.color("orange")
        t.write("=== 부품 상자 & 차량 튜닝 ===", align="center", font=("Arial", 15, "bold"))
        t.goto(0, 122)
        t.color("cyan")
        t.write(f"튜닝: 엔진 Lv.{parts['engine']} | 니트로 Lv.{parts['nitro']} | 자석 Lv.{parts['magnet']}", align="center", font=("Arial", 11, "bold"))
        t.goto(0, 88)
        t.color(th["ui"])
        t.write(f"보유 상자 슬롯 ({len(crates)} / 3개)", align="center", font=("Arial", 12, "bold"))
        for i in range(3):
            yy = 55 - i * 26
            t.goto(0, yy)
            if i < len(crates):
                rem = max(0, int(crates[i] - time.time()))
                status = "개봉 가능! [E]" if rem == 0 else f"대기 ({rem}초 남음) - 즉시개봉 [X] (보석 2개)"
                t.color("lime" if rem == 0 else "yellow")
                t.write(f"슬롯 {i+1}: 희귀 부품 상자 -> {status}", align="center", font=("Arial", 11, "bold"))
            else:
                t.color("gray")
                t.write(f"슬롯 {i+1}: 비어 있음 (주행 120점 이상 달성 시 획득)", align="center", font=("Arial", 10, "normal"))
        if popup_msg:
            t.goto(0, -45)
            t.color("gold")
            t.write(popup_msg, align="center", font=("Arial", 11, "bold"))
        t.goto(0, -82)
        t.color(th["sub"])
        t.write("[E] 완료된 상자 열기  |  [X] 보석 2개로 즉시 열기", align="center", font=("Arial", 11, "bold"))
        t.goto(0, -110)
        t.color("cyan")
        t.write("닫기: [G] 또는 [SPACE]", align="center", font=("Arial", 10, "bold"))

    elif sub_popup == "mission":
        draw_popup_box(-255, -115, 255, 175)
        t.goto(0, 145)
        t.color("lime")
        t.write("=== 일일 보너스 미션 ===", align="center", font=("Arial", 15, "bold"))
        for i, (m_key, m_title, target, r_c, r_g) in enumerate(MISSION_DEFS):
            yy = 100 - i * 38
            cur_v = min(target, missions.get(m_key, 0))
            done = m_key in missions["claimed"]
            ready = (not done) and (cur_v >= target)
            st = "[수령완료]" if done else ("[보상가능!]" if ready else f"({cur_v}/{target})")
            col = "gray" if done else ("yellow" if ready else th["ui"])
            t.goto(0, yy)
            t.color(col)
            t.write(f"{m_title} {st} -> {r_c}C + {r_g}보석", align="center", font=("Arial", 11, "bold"))
        if popup_msg:
            t.goto(0, -35)
            t.color("cyan")
            t.write(popup_msg, align="center", font=("Arial", 11, "bold"))
        t.goto(0, -70)
        t.color("gold")
        t.write("[E] 달성한 미션 보상 모두 받기", align="center", font=("Arial", 12, "bold"))
        t.goto(0, -100)
        t.color(th["sub"])
        t.write("닫기: [J] 또는 [SPACE]", align="center", font=("Arial", 10, "bold"))
    elif sub_popup == "rank":
        draw_popup_box(-250, -75, 250, 170)
        t.goto(0, 140)
        t.color("gold")
        t.write("=== 전체 계정 TOP 5 순위표 ===", align="center", font=("Arial", 15, "bold"))
        top_n = get_top5("high_score")
        top_r = get_top5("rank_score")
        t.goto(-125, 110)
        t.color("yellow")
        t.write("[일반 모드 TOP 5]", align="center", font=("Arial", 12, "bold"))
        t.goto(125, 110)
        t.color("orange")
        t.write("[랭크 모드 TOP 5]", align="center", font=("Arial", 12, "bold"))
        for idx in range(5):
            yy = 82 - idx * 24
            if idx < len(top_n):
                t.goto(-125, yy)
                t.color(th["ui"])
                t.write(f"{idx+1}위. {top_n[idx][0]} ({top_n[idx][1]}점)", align="center", font=("Arial", 11, "normal"))
            if idx < len(top_r):
                t.goto(125, yy)
                t.color(th["ui"])
                t.write(f"{idx+1}위. {top_r[idx][0]} ({top_r[idx][1]}점)", align="center", font=("Arial", 11, "normal"))
        t.goto(0, -60)
        t.color("cyan")
        t.write("닫기: [T] 또는 [SPACE]", align="center", font=("Arial", 11, "bold"))

    elif sub_popup == "sys":
        draw_popup_box(-240, -85, 240, 160)
        t.goto(0, 128)
        t.color("cyan")
        t.write("=== 시스템 & 눈 보호 설정 ===", align="center", font=("Arial", 14, "bold"))
        t.goto(0, 82)
        t.color(th["ui"])
        t.write(f"[B] 화면 밝기/테마 변경: {th['name']}", align="center", font=("Arial", 13, "bold"))
        t.goto(0, 44)
        t.color(th["ui"])
        t.write(f"[M] 효과음 설정: {'켜짐 (ON)' if sound_on else '꺼짐 (OFF)'}", align="center", font=("Arial", 13, "bold"))
        t.goto(0, 5)
        t.color("lightgreen")
        t.write("장시간 플레이 시 '눈보호 세피아' 테마를 권장합니다.", align="center", font=("Arial", 10, "normal"))
        if state == "play":
            t.goto(0, -30)
            t.color("yellow")
            t.write("[R] 현재 레이스 포기 및 로비로 복귀", align="center", font=("Arial", 11, "bold"))
        t.goto(0, -68)
        t.color("cyan")
        t.write("닫기: [S] 또는 [SPACE]", align="center", font=("Arial", 11, "bold"))

    elif paused and state == "play":
        draw_popup_box(-210, -55, 210, 95)
        t.goto(0, 55)
        t.color("yellow")
        t.write("|| GAME PAUSED ||", align="center", font=("Arial", 18, "bold"))
        t.goto(0, 12)
        t.color(th["ui"])
        t.write("[P] 또는 [SPACE] 계속하기", align="center", font=("Arial", 12, "bold"))
        t.goto(0, -25)
        t.color("cyan")
        t.write("[S] 시스템 설정  |  [R] 로비로 이동", align="center", font=("Arial", 11, "bold"))

def draw_lobby_screen():
    global lobby_angle
    th = THEMES[theme_idx]
    lobby_angle += 0.04
    for r in (55, 70):
        pts = [project(math.cos(a) * r, -45, 175 + math.sin(a) * r) for a in [i * 0.314 for i in range(21)]]
        t.pensize(1); t.color(th["line"])
        t.penup(); t.goto(pts[0]); t.pendown()
        for p in pts[1:]: t.goto(p)

    v_id, v_name, v_p = VEHICLES[sel_v]
    c_id, c_name, c_p = COLORS[sel_c]
    w_id, w_name, w_p = WRAPS[sel_w]
    m_id, m_name = MODES[mode_idx]
    draw_3d_vehicle(0, -25, 175, c_id, v_id, w_id, True, lobby_angle)

    t.penup()
    t.goto(0, 262); t.color("cyan"); t.write("3D GARAGE & HEIST LOBBY", align="center", font=("Arial", 18, "bold"))
    t.goto(-285, 236); t.color("lightgreen"); t.write(f"DRIVER: {current_user}", font=("Arial", 11, "bold"))
    t.goto(-285, 216); t.color("gold"); t.write(f"코인: {coins} C  |  보석: {gems} 💎", font=("Arial", 11, "bold"))
    t.goto(95, 236); t.color("yellow"); t.write(f"일반 최고: {high_score}", font=("Arial", 11, "bold"))
    t.goto(95, 216); t.color("orange"); t.write(f"랭크 최고: {rank_score}", font=("Arial", 11, "bold"))

    t.goto(-285, 186); t.color("gold" if not att_claimed_today else th["sub"]); t.write("[Q] 출석부" + ("(!)" if not att_claimed_today else ""), font=("Arial", 10, "bold"))
    t.goto(-195, 186); t.color("orange" if crates else th["sub"]); t.write(f"[G] 상자({len(crates)})", font=("Arial", 10, "bold"))
    t.goto(-105, 186); t.color("lime"); t.write("[J] 미션", font=("Arial", 10, "bold"))
    t.goto(55, 186); t.color(th["sub"]); t.write("[T] TOP5 순위표", font=("Arial", 10, "bold"))
    t.goto(180, 186); t.color(th["sub"]); t.write("[S] 시스템", font=("Arial", 10, "bold"))

    v_tag = "보유중" if v_id in owned_v else f"{v_p} C"
    c_tag = "보유중" if c_id in owned_c else f"{c_p} C"
    w_tag = "보유중" if w_id in owned_w else ("7일출석 보상" if w_id == "holo" else f"{w_p} C")

    t.goto(0, -125); t.color(th["ui"]); t.write(f"[1] 차종: {v_name} ({v_tag})", align="center", font=("Arial", 12, "bold"))
    t.goto(0, -152); t.color(c_id); t.write(f"[2] 색상: {c_name} ({c_tag})", align="center", font=("Arial", 12, "bold"))
    t.goto(0, -179); t.color("violet"); t.write(f"[3] 래핑: {w_name} ({w_tag})", align="center", font=("Arial", 12, "bold"))
    t.goto(0, -208); t.color("deepskyblue"); t.write(f"[4] 게임 모드: {m_name}", align="center", font=("Arial", 13, "bold"))

    need = (v_p if v_id not in owned_v else 0) + (c_p if c_id not in owned_c else 0) + (w_p if w_id not in owned_w else 0)
    t.goto(0, -250)
    if w_id == "holo" and "holo" not in owned_w:
        t.color("magenta"); t.write("7일차 누적 출석을 달성하면 잠금 해제됩니다!", align="center", font=("Arial", 12, "bold"))
    elif need > 0:
        t.color("gold" if coins >= need else "red")
        t.write(f"[SPACE] 선택 항목 일괄 구매 ({need} C 필요)", align="center", font=("Arial", 13, "bold"))
    elif m_id == "heist" and v_id == "police":
        t.color("red"); t.write("도주 모드에서는 경찰차 스킨을 사용할 수 없습니다!", align="center", font=("Arial", 12, "bold"))
    else:
        t.color("lime"); t.write("[SPACE] 출격!  |  [ESC] 저장 후 종료", align="center", font=("Arial", 14, "bold"))

    draw_popups()
try:
    while running:
        t.clear()
        if not paused:
            frame_tick += 1
            if shake_timer > 0:
                shake_timer -= 1

        if state == "lobby":
            draw_lobby_screen()
        elif state == "cutscene":
            draw_cutscene()
        elif state == "play":
            v_id, c_id, w_id = VEHICLES[sel_v][0], COLORS[sel_c][0], WRAPS[sel_w][0]
            m_id = MODES[mode_idx][0]

            if not paused:
                if boost_timer > 0:
                    boost_timer -= 1
                if magnet_timer > 0:
                    magnet_timer -= 1

                nitro_bonus = 0
                drain = max(0.6, 1.4 - (parts["nitro"] - 1) * 0.18)
                if keys["shift"] and nitro_fuel > 1.0:
                    nitro_fuel = max(0.0, nitro_fuel - drain)
                    nitro_bonus = 11
                    if keys["a"] or keys["d"]:
                        drift_frames += 1
                        if drift_frames >= 22:
                            missions["drift"] = missions.get("drift", 0) + 1
                            drift_frames = 0
                else:
                    nitro_fuel = min(100.0, nitro_fuel + 0.45 + (parts["nitro"] - 1) * 0.1)
                    drift_frames = 0

                cur_speed = enemy_speed + nitro_bonus + (16 if boost_timer > 0 else 0)
                lat_speed = 11 if v_id == "f1" else 8

                if keys["a"] and player_x > -120:
                    player_x -= lat_speed
                if keys["d"] and player_x < 120:
                    player_x += lat_speed
                if is_jumping:
                    player_y += jump_vel
                    jump_vel -= 1.2
                    if player_y <= -35:
                        player_y, is_jumping, jump_vel = -35, False, 0

                for i in range(len(road_lines)):
                    road_lines[i] = road_lines[i] - cur_speed + (
                        750 if road_lines[i] - cur_speed < 100 else 0
                    )
                for item in scenery:
                    item[2] -= cur_speed
                    if item[2] < 100:
                        item[2] += 800
                        if item[0] == "building":
                            item[3] = random.randint(120, 240)
            else:
                cur_speed = 0

            draw_scenery()
            draw_road()
            if cam_idx != 1:
                p_col = (
                    random.choice(["cyan", "white", "yellow"])
                    if (boost_timer > 0 and not paused)
                    else c_id
                )
                draw_3d_vehicle(player_x, player_y, 150, p_col, v_id, w_id, True)

            if m_id == "heist":
                heist_level = 1 + score // 180
                if not paused and boss_data is None and score >= next_boss_score:
                    b_type = random.choice(["swat", "chopper"])
                    boss_data = {
                        "type": b_type,
                        "x": 0.0,
                        "y": 55 if b_type == "chopper" else -35,
                        "z": 520,
                        "timer": 420,
                        "dir": 1,
                    }
                    play_sfx("boss")

                if boss_data is not None:
                    if not paused:
                        boss_data["timer"] -= 1
                        if boss_data["type"] == "chopper":
                            boss_data["x"] += boss_data["dir"] * 4.5
                            if abs(boss_data["x"]) > 95:
                                boss_data["dir"] *= -1
                            if frame_tick % 28 == 0:
                                projectiles.append(
                                    ["missile", boss_data["x"], 40, boss_data["z"], cur_speed + 12]
                                )
                                play_sfx("laser")
                        else:
                            boss_data["x"] += (player_x - boss_data["x"]) * 0.03
                            if frame_tick % 45 == 0:
                                projectiles.append(
                                    ["laser", boss_data["x"], -35, boss_data["z"] - 45, cur_speed + 15]
                                )
                                play_sfx("laser")
                    draw_boss_entity(boss_data)

                    if not paused:
                        hit_b = (
                            boss_data["type"] == "swat"
                            and abs(boss_data["z"] - 150) < 85
                            and abs(boss_data["x"] - player_x) < 68
                        )
                        if hit_b and boost_timer > 0:
                            spawn_explosion(boss_data["x"], 0, boss_data["z"], 40)
                            play_sfx("smash")
                            coins += 150
                            score += 200
                            missions["boss"] = missions.get("boss", 0) + 1
                            boss_data = None
                            next_boss_score = score + 350
                        elif hit_b:
                            finish_run(m_id)
                            spawn_explosion(player_x, player_y + 5, 150, 35)
                            play_sfx("crash")
                        elif boss_data["timer"] <= 0:
                            spawn_explosion(boss_data["x"], 10, boss_data["z"], 35)
                            play_sfx("buy")
                            coins += 150
                            score += 150
                            missions["boss"] = missions.get("boss", 0) + 1
                            boss_data = None
                            next_boss_score = score + 350

                elif not paused and frame_tick % max(35, 95 - heist_level * 8) == 0:
                    ep = random.choice(enemies)
                    if ep[2] > 260:
                        if heist_level >= 2 and random.random() < 0.45:
                            projectiles.append(
                                ["laser", ep[0], -35, ep[2] - 35, cur_speed + 14]
                            )
                        else:
                            projectiles.append(
                                ["bullet", ep[0], -28, ep[2] - 35, cur_speed + 18]
                            )
                        play_sfx("laser")

            for pr in projectiles[:]:
                if not paused:
                    pr[3] -= pr[4]
                    if pr[0] == "missile" and pr[2] > -35:
                        pr[2] = max(-35, pr[2] - 2.6)
                if pr[3] < 90:
                    projectiles.remove(pr)
                    continue
                if pr[0] == "laser":
                    draw_cuboid(pr[1], pr[2], pr[3], 34, 3, 4, "red", 2)
                    hit_p = (
                        abs(pr[3] - 150) < 32
                        and abs(pr[1] - player_x) < 48
                        and player_y < -16
                    )
                elif pr[0] == "missile":
                    draw_cuboid(pr[1], pr[2], pr[3], 7, 7, 14, "orangered", 2)
                    hit_p = (
                        abs(pr[3] - 150) < 38
                        and abs(pr[1] - player_x) < 30
                        and abs(pr[2] - player_y) < 25
                    )
                else:
                    draw_cuboid(pr[1], pr[2], pr[3], 4, 4, 12, "yellow", 2)
                    hit_p = (
                        abs(pr[3] - 150) < 35
                        and abs(pr[1] - player_x) < 24
                        and abs(pr[2] - player_y) < 22
                    )
                if hit_p and not paused:
                    projectiles.remove(pr)
                    if boost_timer > 0:
                        pass
                    elif shield_hits > 0:
                        shield_hits -= 1
                        spawn_explosion(player_x, player_y + 5, 150, 15)
                        play_sfx("smash")
                    else:
                        finish_run(m_id)
                        spawn_explosion(player_x, player_y + 5, 150, 35)
                        play_sfx("crash")

            mag_range = 420 + (parts["magnet"] - 1) * 90
            for it in items:
                if not paused:
                    it[2] -= cur_speed
                    if (
                        magnet_timer > 0
                        and it[3] in ("bronze", "silver", "gold")
                        and it[2] < mag_range
                    ):
                        it[0] += (player_x - it[0]) * 0.2
                    if it[2] < 100:
                        it[:] = make_item(900)
                draw_item(it[0], it[1], it[2], it[3])
                if (
                    not paused
                    and abs(it[2] - 150) < 45
                    and abs(it[0] - player_x) < 36
                    and abs(it[1] - player_y) < 30
                ):
                    if it[3] in ("bronze", "silver", "gold"):
                        missions["coins"] = missions.get("coins", 0) + 1
                    if it[3] == "bronze":
                        coins += 10
                        score += 15
                        play_sfx("coin")
                    elif it[3] == "silver":
                        coins += 25
                        score += 35
                        play_sfx("coin")
                    elif it[3] == "gold":
                        coins += 50
                        score += 80
                        play_sfx("buy")
                    elif it[3] == "boost":
                        boost_timer = 175
                        score += 50
                        play_sfx("boost")
                    elif it[3] == "magnet":
                        magnet_timer = 350 + (parts["magnet"] - 1) * 60
                        score += 30
                        play_sfx("shield")
                    elif it[3] == "shield":
                        shield_hits = 1
                        score += 30
                        play_sfx("shield")
                    it[:] = make_item(950)

            for enemy in enemies:
                if not paused:
                    enemy[2] -= cur_speed
                    if enemy[2] < 90:
                        enemy[:] = make_enemy(850)
                        score += 15 if m_id == "rank" else 10
                        inc = 2.0 if m_id == "rank" else 1.5
                        max_s = 40 if m_id == "rank" else 34
                        base_s = (16 if m_id == "rank" else 12) + (parts["engine"] - 1) * 1.2
                        enemy_speed = min(max_s, base_s + (score // 60) * inc)
                draw_3d_vehicle(
                    enemy[0],
                    enemy[1],
                    enemy[2],
                    enemy[3],
                    enemy[4],
                    enemy[5],
                    False,
                )

                z_lim = 95 if (enemy[4] == "truck" or v_id == "truck") else 62
                hit_z = abs(enemy[2] - 150) < z_lim
                hit_x = abs(enemy[0] - player_x) < 39
                hit_y = (
                    True
                    if (enemy[4] == "truck" or v_id == "truck")
                    else abs(enemy[1] - player_y) < 25
                )

                if not paused and hit_z and hit_x and hit_y:
                    if boost_timer > 0:
                        spawn_explosion(enemy[0], enemy[1] + 5, enemy[2], 20)
                        play_sfx("smash")
                        score += 25
                        enemy[:] = make_enemy(950)
                    elif shield_hits > 0:
                        shield_hits -= 1
                        spawn_explosion(enemy[0], enemy[1] + 5, enemy[2], 20)
                        play_sfx("smash")
                        enemy[:] = make_enemy(950)
                    else:
                        finish_run(m_id)
                        spawn_explosion(
                            (player_x + enemy[0]) / 2, player_y + 5, 150, 35
                        )
                        play_sfx("crash")

            update_particles()
            th = THEMES[theme_idx]
            t.penup()
            t.goto(-280, 260)
            t.color("yellow")
            t.write(f"SCORE: {score}", font=("Arial", 14, "bold"))
            t.goto(-280, 240)
            t.color("gold")
            t.write(f"COINS: {coins} C | {gems} 💎", font=("Arial", 11, "bold"))
            t.goto(-280, 220)
            t.color("cyan")
            t.write(f"NITRO: {int(nitro_fuel)}%", font=("Arial", 11, "bold"))
            t.goto(115, 260)
            t.color("lightgreen")
            t.write(f"SPEED: {cur_speed:.1f}", font=("Arial", 13, "bold"))
            t.goto(115, 240)
            t.color(th["sub"])
            t.write(f"시점[C]: {CAM_NAMES[cam_idx]}", font=("Arial", 10, "bold"))
            if m_id == "heist":
                t.goto(115, 220)
                t.color("red")
                b_txt = (
                    f"BOSS 출현! ({boss_data['timer']//50}s)"
                    if boss_data
                    else f"경찰 경계 Lv.{heist_level}"
                )
                t.write(b_txt, font=("Arial", 11, "bold"))
            if boost_timer > 0 or magnet_timer > 0 or shield_hits > 0:
                tags = []
                if boost_timer > 0:
                    tags.append("부스트무적")
                if magnet_timer > 0:
                    tags.append("코인자석")
                if shield_hits > 0:
                    tags.append("쉴드ON")
                t.goto(0, 195)
                t.color("cyan")
                t.write(" / ".join(tags), align="center", font=("Arial", 12, "bold"))
            t.goto(0, -282)
            t.color(th["sub"])
            t.write(
                "이동:A/D | 점프:Space | 가속:Shift | 시점:C | 정지:P | 설정:S",
                align="center",
                font=("Arial", 9, "normal"),
            )
            draw_popups()

        else:
            draw_scenery()
            draw_road()
            for e in enemies:
                draw_3d_vehicle(e[0], e[1], e[2], e[3], e[4], e[5], False)
            update_particles()
            t.penup()
            t.goto(0, 60)
            t.color("red")
            t.write("CRASH! GAME OVER", align="center", font=("Arial", 26, "bold"))
            t.goto(0, 22)
            t.color("yellow")
            t.write(
                f"[{MODES[mode_idx][1]}] 최종 점수: {score}",
                align="center",
                font=("Arial", 15, "bold"),
            )
            t.goto(0, -10)
            t.color("lightgreen")
            t.write(run_reward_summary, align="center", font=("Arial", 12, "bold"))
            t.goto(0, -48)
            t.color("cyan")
            t.write(
                "[R] 로비(상점/상자)로 이동  |  [ESC] 저장 후 종료",
                align="center",
                font=("Arial", 12, "bold"),
            )

        screen.update()
        time.sleep(0.02)
    save_user_data()
    screen.bye()
except (turtle.Terminator, Exception):
    save_user_data()



