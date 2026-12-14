import math
import os
import random
import sys
import unicodedata #ai 활용시작
from pathlib import Path
import pygame
from ui_skin import UISkin, draw_text_outlined, draw_next_arrow

try:
    from PIL import Image, ImageFilter, ImageChops
except ImportError:
    import subprocess
    print("pillow를 설치하는 중입니다. 잠시만 기다려주세요...")
    subprocess.check_call([sys.executable, "-m", "pip", "install", "pillow"])
    from PIL import Image, ImageFilter, ImageChops #ai 활용 끝

MODE = "game"
TITLE = "이공관을 향해 달려라!"
SCREEN_W, SCREEN_H, ART_H = 1280, 720, 470
GAME_W, GAME_H = 960, 540        
FPS = 60
TYPE_INTERVAL_MS = 40            

DARK = (23, 29, 49)
GOLD = (241, 209, 157)
CREAM = (251, 248, 241)
MUTED = (174, 184, 204)

GROUND_Y = 500         #ai 활용 시작
PLAYER_X = 170
TOTAL_OBSTACLES = 20
SCROLL_SPEED = 7
GRAVITY = 0.6
JUMP_POWER = 11
MAX_JUMPS = 2
FIRST_OBSTACLE_X = 1100
GAP_MIN, GAP_MAX = 450, 700
FINISH_PADDING = 600
BIG_OBSTACLE_CHANCE = 0.3
EXTRA_GAP_AFTER_BIG = 150
DOOR_X = GAME_W // 2
BG_BLEND = 0.05
BG_ZOOM = 0
PETAL_COUNT = 35
RUN_ANIM_SPEED = 5
BG_FRAME_PICK = None  #ai 활용 끝

TEST_SCORE = None #ai 활용 시작

SEAT_BY_SCORE = [(20, 1), (15, 2), (10, 3), (0, 4)]
ROW_NAMES = {
    1: "맨 앞자리 (1번째 줄)",
    2: "2번째 줄",
    3: "3번째 줄",
    4: "맨 뒷자리 (4번째 줄)",
}
SEAT_ROWS, SEAT_COLS, MY_COL = 4, 6, 2
WEEK6_EVENT = "week6_run"

BASE_DIR = Path(__file__).resolve().parent
SEARCH_DIRS = [
    BASE_DIR / "assets",
    BASE_DIR / "assets" / "6주차_스토리",
    BASE_DIR / "6주차_스토리",
    BASE_DIR,
]
#ai 활용 끝
 
BG_DEFAULT = "6주차_bg.gif"
PLAYER_DEFAULT = "6주차_게임캐릭터.png"
OBSTACLE_DEFAULT = "6주차_장애물.gif"
FONT_FILE = "6주차_글씨체.ttf"
BGM_FILE = "6주차_배경음.wav"     
BGM_VOLUME = 0.45

#ai활용 시작
CROP_RUN = [
    (405, 61, 638, 338), (643, 64, 887, 335), (887, 61, 1129, 348),
    (1154, 51, 1371, 351), (1403, 50, 1601, 349),
]
CROP_JUMP = (404, 349, 658, 652)
CROP_IDLE = (75, 90, 355, 550)
SCALE_RUN = 0.46
SCALE_IDLE = 0.34

OBSTACLE_TYPES = [
    {"frame": 5,  "height": 45,  "jump": 1},
    {"frame": 8,  "height": 55,  "jump": 1},
    {"frame": 0,  "height": 50,  "jump": 1},
    {"frame": 12, "height": 55,  "jump": 1},
    {"frame": 2,  "height": 100, "jump": 2},
    {"frame": 10, "height": 100, "jump": 2},
    {"frame": 15, "height": 100, "jump": 2},
]
OBSTACLE_WORDS = ("타일", "바위", "쓰레기", "tile", "rock", "trash", "obstacle", "장애물")
#ai 활용 끝
PROLOGUE = [
    {
        "title": "자취방 - 아침 (알람)",
        "bg": "6주차_1_알람.png",
        "lines": [
            ("내레이션", "띠리리링— 띠리리링—"),
            ("내레이션", "알람이 꺼지고, 방 안은 다시 조용해졌다."),
            ("내레이션", "……그리고 시간이 흘렀다."),
        ],
    },
    {
        "title": "자취방 - 늦잠",
        "bg": "6주차_늦잠.png",
        "lines": [
            ("내레이션", "커튼 사이로 들어온 햇살이 눈꺼풀을 두드린다."),
        ],
    },
    {
        "title": "자취방 - 시계 확인 (늦잠!)",
        "bg": "6주차_2_늦잠.png",
        "lines": [
            ("나", "……8시 47분?"),
            ("나", "9시 수업인데?!"),
        ],
    },
    {
        "title": "자취방 - 급하게 준비",
        "bg": "6주차_3_준비.png",
        "lines": [
            ("내레이션", "이불을 걷어차고 벌떡 일어났다."),
            ("나", "가방, 노트북, 충전기… 하 양치도 해야 하고 정신없어!!"),
        ],
    },
    {
        "title": "자취방 - 출발",
        "bg": "6주차_현관문.png",
        "lines": [
            ("나", "벌써 6주차인데 여기서 지각하면... 아냐, 일단 출발하자."),
        ],
    },
    {
        "title": "집 앞 - 수업 들으러 출발",
        "bg": "6주차_출발.png",
        "lines": [
            ("나", "지금 이공관까지 전력으로 뛰면 아슬아슬하게 세이브야!"),
            ("나", "길에 뭐가 떨어져 있든 전부 뛰어넘어 주겠어. 얼른 수업 들으러 가자!"),
        ],
    },
]

ARRIVE_SCENES = [
    {
        "title": "이공관 앞 - 도착",
        "bg": "6주차_도착.png",
        "lines": [
            ("내레이션", "전력 질주한 끝에, 드디어 이공관 앞에 도착했다."),
            ("나", "하아…… 하아…… 도착……!"),
        ],
    },
    {
        "title": "B204 강의실 - 문 앞",
        "bg": "6주차_6_강의실문.jpg",
        "lines": [
            ("내레이션", "B204호, 파이썬 응용. 문틈 사이로 강의실 안이 보였다."),
            ("나", "(교수님 벌써 와 계시잖아……!)"),
            ("나", "(살금살금…… 최대한 조용히 들어가자.)"),
        ],
    },
]

SEAT_SCENES = {
    1: [
        {
            "title": "강의실 - 맨 앞자리 (1번째 줄)",
            "bg": "6주차_자리1_맨앞.png",
            "lines": [
                ("나", "뛰어온 보람이 있네…… 맨 앞자리다!"),
                ("내레이션", "자리에 앉아 숨을 고르자, 교수님이 나를 보고 방긋 웃으셨다."),
                ("나", "(교수님이 날 보고 웃어주셨어..!!)"),
                ("나", "칠판 글씨도 잘 보이고…… 오늘 수업은 왠지 쏙쏙 들어올 것 같아!"),
            ],
        },
    ],
    2: [
        {
            "title": "강의실 - 2번째 줄",
            "bg": "6주차_자리2.png",
            "lines": [
                ("나", "휴…… 이 정도면 충분히 좋은 자리지."),
            ],
        },
    ],
    3: [
        {
            "title": "강의실 - 3번째 줄",
            "bg": "6주차_자리3.png",
            "lines": [
                ("내레이션", "강의실은 이미 반쯤 차 있었다. 세 번째 줄에 겨우 자리를 잡았다."),
                ("나", "중간 자리라…… 괜찮을까...."),
            ],
        },
    ],
    4: [
        {
            "title": "강의실 - 맨 뒷자리 (4번째 줄)",
            "bg": "6주차_자리4_맨뒤.png",
            "lines": [
                ("나", "(으…… 결국 맨 뒷자리네.)"),
                ("내레이션", "고개를 푹 숙인 채 살금살금 걸어가, 맨 뒷줄 구석에 앉았다."),
            ],
        },
        {
            "title": "강의실 - 맨 뒷자리",
            "bg": "6주차_고민.png",
            "lines": [
                ("나", "(그래도 출석은 했으니까…… 다른 활동으로 호감도를 올려야겠다.)"),
            ],
        },
    ],
}

EPILOGUE = []

#ai 활용 시작
def nfc(text):
    return unicodedata.normalize("NFC", text)

def find_asset_file(filename, ext=None, prefer=(), skip=(), skip_words=()):
    """assets 및 하위 폴더에서 한글 자소/확장자 차이를 무시하고 파일을 찾는다."""
    wanted_nfc = nfc(filename)
    wanted_stem = nfc(Path(filename).stem).lower()
    skip_names = {nfc(Path(s).name) for s in skip if s}

    for folder in SEARCH_DIRS:
        if not folder.is_dir():
            continue
        for f in os.listdir(folder):
            if nfc(f) == wanted_nfc:
                return str(folder / f)

    img_exts = (".png", ".jpg", ".jpeg", ".webp", ".bmp", ".gif")
    for folder in SEARCH_DIRS:
        if not folder.is_dir():
            continue
        for f in os.listdir(folder):
            p = Path(f)
            if nfc(p.stem).lower() == wanted_stem and p.suffix.lower() in img_exts:
                return str(folder / f)

    if ext and prefer:
        for folder in SEARCH_DIRS:
            if not folder.is_dir():
                continue
            cands = [
                f for f in os.listdir(folder)
                if f.lower().endswith(ext)
                and nfc(f) not in skip_names
                and not any(w in nfc(f).lower() for w in skip_words)
            ]
            for word in prefer:
                for f in cands:
                    if word in nfc(f).lower():
                        return str(folder / f)
    return ""

def draw_text(surface, font, text, xy, color=CREAM, center=False):
    rendered = font.render(str(text), True, color)
    rect = rendered.get_rect(center=xy) if center else rendered.get_rect(topleft=xy)
    surface.blit(rendered, rect)

def wrap_text(text, font, max_width):
    lines, line = [], ""
    for char in text:
        if font.size(line + char)[0] > max_width and line:
            lines.append(line)
            line = char
        else:
            line += char
    if line:
        lines.append(line)
    return lines

def calc_score(avoided):
    if avoided >= 16:
        return 20
    elif avoided >= 11:
        return 15
    elif avoided >= 6:
        return 10
    return 5

def score_to_row(score):
    for need, row in SEAT_BY_SCORE:
        if score >= need:
            return row
    return SEAT_ROWS

def keep_main_part(sprite):
    alpha = sprite.getchannel("A").point(lambda v: 255 if v > 60 else 0)
    cell = 4
    small = alpha.filter(ImageFilter.MaxFilter(5)).resize(
        (sprite.width // cell + 1, sprite.height // cell + 1), Image.BOX
    )
    sw, sh = small.size
    on = [[small.getpixel((x, y)) > 0 for x in range(sw)] for y in range(sh)]
    seen = [[False] * sw for _ in range(sh)]
    best = []
    for y in range(sh):
        for x in range(sw):
            if on[y][x] and not seen[y][x]:
                stack = [(x, y)]
                seen[y][x] = True
                comp = []
                while stack:
                    cx, cy = stack.pop()
                    comp.append((cx, cy))
                    for dx in (-1, 0, 1):
                        for dy in (-1, 0, 1):
                            nx, ny = cx + dx, cy + dy
                            if 0 <= nx < sw and 0 <= ny < sh and on[ny][nx] and not seen[ny][nx]:
                                seen[ny][nx] = True
                                stack.append((nx, ny))
                if len(comp) > len(best):
                    best = comp
    keep = Image.new("L", (sw, sh), 0)
    for x, y in best:
        keep.putpixel((x, y), 255)
    keep = keep.resize((sw * cell, sh * cell), Image.NEAREST).crop((0, 0, sprite.width, sprite.height))
    sprite.putalpha(ImageChops.multiply(sprite.getchannel("A"), keep))
    return sprite

def cut_sprite(sheet, box, scale):
    sprite = keep_main_part(sheet.crop(box))
    bbox = sprite.getchannel("A").point(lambda v: 255 if v > 60 else 0).getbbox()
    if bbox:
        sprite = sprite.crop(bbox)
    sprite = sprite.resize(
        (max(1, int(sprite.width * scale)), max(1, int(sprite.height * scale))),
        Image.LANCZOS,
    )
    return pygame.image.frombuffer(sprite.tobytes(), sprite.size, "RGBA").convert_alpha()

class Week6:
    def __init__(self, state=None, fonts=None, load_image=None):
        self.state = state
        self.fonts = fonts or self._default_fonts()
        self.skin = UISkin()

        self.canvas = pygame.Surface((GAME_W, GAME_H))
        self._font_cache = {}
        self._story_img_cache = {}

        bg_path = find_asset_file(BG_DEFAULT, ".gif", prefer=("6주차_bg", "배경", "background", "bg"), skip_words=OBSTACLE_WORDS)
        obs_path = find_asset_file(OBSTACLE_DEFAULT, ".gif", prefer=OBSTACLE_WORDS, skip=(bg_path,))
        player_path = find_asset_file(PLAYER_DEFAULT, ".png", prefer=("6주차_게임캐릭터", "캐릭터", "character", "player"))

        self.bg_frames = self._load_gif_frames(bg_path)
        self.run_imgs, self.jump_img, self.idle_img = self._load_player_images(player_path)
        obstacle_types = self._load_obstacles(obs_path)
        self.small_types = [o for o in obstacle_types if o["jump"] == 1]
        self.big_types = [o for o in obstacle_types if o["jump"] == 2]

        self.buttons = {
            "previous": pygame.Rect(899, 653, 150, 51),
            "next": pygame.Rect(1060, 653, 174, 51),
            "start_game": pygame.Rect(465, 495, 350, 68),
            "retry_game": pygame.Rect(305, 515, 310, 66),
            "to_classroom": pygame.Rect(665, 515, 310, 66),
            "finish_week": pygame.Rect(860, 560, 320, 64),
        }
        self.phase = "prologue"
        self.story_scenes = PROLOGUE
        self.scene_index = 0
        self.dialogue_index = 0
        self.visible_chars = 0
        self.type_elapsed_ms = 0

        self.affection = 0
        self.seat_row = 4
        self.result_tick = 0
        self.reset_minigame()

    def _default_fonts(self):
        path = pygame.font.match_font("malgungothic") or pygame.font.match_font("applegothic")
        return {
            "small": pygame.font.Font(path, 21),
            "medium": pygame.font.Font(path, 25),
            "body": pygame.font.Font(path, 31),
            "large": pygame.font.Font(path, 40),
            "hud": pygame.font.Font(path, 15),
        }

    def _get_canvas_font(self, size):
        if size not in self._font_cache:
            font_path = find_asset_file(FONT_FILE, ".ttf", prefer=("6주차",))
            if font_path and os.path.exists(font_path):
                self._font_cache[size] = pygame.font.Font(font_path, size)
            else:
                self._font_cache[size] = pygame.font.SysFont(
                    "malgungothic,applegothic,nanumgothic,notosanscjkkr,arial", size, bold=True
                )
        return self._font_cache[size]

    def _draw_canvas_text(self, text, size, color, center=None, topleft=None):
        font = self._get_canvas_font(size)
        surf = font.render(text, True, color)
        outline = font.render(text, True, (30, 30, 40))
        rect = surf.get_rect()
        if center:
            rect.center = center
        if topleft:
            rect.topleft = topleft
        for dx, dy in ((-2, 0), (2, 0), (0, -2), (0, 2)):
            self.canvas.blit(outline, rect.move(dx, dy))
        self.canvas.blit(surf, rect)

    def _get_story_image(self, filename):
        if not filename:
            return None
        if filename not in self._story_img_cache:
            path = find_asset_file(filename)
            if path and os.path.exists(path):
                try:
                    raw = pygame.image.load(path).convert()
                    self._story_img_cache[filename] = pygame.transform.smoothscale(raw, (SCREEN_W, ART_H))
                except pygame.error:
                    self._story_img_cache[filename] = None
            else:
                self._story_img_cache[filename] = None
        return self._story_img_cache[filename]

    def _load_gif_frames(self, path):
        frames = []
        if path and os.path.exists(path):
            gif = Image.open(path)
            for i in range(gif.n_frames):
                gif.seek(i)
                img = gif.convert("RGB").resize((GAME_W, GAME_H), Image.LANCZOS)
                frames.append(pygame.image.frombuffer(img.tobytes(), img.size, "RGB").convert())
        if BG_FRAME_PICK:
            frames = [frames[i] for i in BG_FRAME_PICK if i < len(frames)]
        if not frames:
            fallback = pygame.Surface((GAME_W, GAME_H))
            fallback.fill((135, 206, 235))
            pygame.draw.rect(fallback, (150, 150, 160), (0, GROUND_Y - 20, GAME_W, GAME_H))
            frames.append(fallback)
        return frames

    def _load_player_images(self, path):
        if path and os.path.exists(path):
            sheet = Image.open(path).convert("RGBA")
            if sheet.width < 1000:
                one = cut_sprite(sheet, (0, 0, sheet.width, sheet.height), 125 / sheet.height)
                return [one], one, one
            runs = [cut_sprite(sheet, box, SCALE_RUN) for box in CROP_RUN]
            return runs, cut_sprite(sheet, CROP_JUMP, SCALE_RUN), cut_sprite(sheet, CROP_IDLE, SCALE_IDLE)
        surf = pygame.Surface((70, 125), pygame.SRCALPHA)
        surf.fill((255, 140, 0, 255))
        return [surf], surf, surf

    def _load_obstacles(self, path):
        gif = Image.open(path) if (path and os.path.exists(path)) else None
        result = []
        for t in OBSTACLE_TYPES:
            h = t["height"]
            if gif is not None and t["frame"] < gif.n_frames:
                gif.seek(t["frame"])
                sprite = gif.convert("RGBA")
                bbox = sprite.getchannel("A").point(lambda v: 255 if v > 60 else 0).getbbox()
                if bbox:
                    sprite = sprite.crop(bbox)
                w = max(1, round(sprite.width * h / sprite.height))
                sprite = sprite.resize((w, h), Image.LANCZOS)
                img = pygame.image.frombuffer(sprite.tobytes(), sprite.size, "RGBA").convert_alpha()
            else:
                w = int(h * 0.9)
                img = pygame.Surface((w, h), pygame.SRCALPHA)
                pygame.draw.rect(img, (176, 112, 60), (0, 0, w, h), border_radius=6)
                pygame.draw.rect(img, (96, 56, 28), (0, 0, w, h), 4, border_radius=6)
            result.append({"img": img, "w": w, "h": h, "jump": t["jump"]})
        return result

    def _start_bgm(self):
        """달리기가 시작될 때 배경음악을 처음부터 반복 재생한다."""
        if not pygame.mixer.get_init():
            return
        path = find_asset_file(BGM_FILE)
        if not path:
            print(f"[6주차 배경음] assets 폴더에서 {BGM_FILE} 파일을 찾을 수 없어요")
            return
        try:
            pygame.mixer.music.load(path)
            pygame.mixer.music.set_volume(BGM_VOLUME)
            pygame.mixer.music.play(-1)      # -1 = 끝나면 처음부터 계속 반복
        except pygame.error as error:
            print("[6주차 배경음]", error)

    def _stop_bgm(self):
        if pygame.mixer.get_init():
            pygame.mixer.music.stop()


    def reset_minigame(self):
        self.player_cx = PLAYER_X
        self.y = float(GROUND_Y)
        self.vel_y = 0.0
        self.jump_count = 0
        self.invincible = 0
        self.tick = 0
        self.world_x = 0.0

        self.obstacles = []
        x = FIRST_OBSTACLE_X
        prev_big = False
        for _ in range(TOTAL_OBSTACLES):
            use_big = bool(self.big_types) and not prev_big and random.random() < BIG_OBSTACLE_CHANCE
            kind = random.choice(self.big_types if use_big or not self.small_types else self.small_types)
            self.obstacles.append({
                "wx": x, "w": kind["w"], "h": kind["h"], "img": kind["img"], "jump": kind["jump"],
                "hit": False, "passed": False,
            })
            x += random.randint(GAP_MIN, GAP_MAX) + (EXTRA_GAP_AFTER_BIG if kind["jump"] == 2 else 0)
            prev_big = kind["jump"] == 2
        self.end_x = self.obstacles[-1]["wx"] + FINISH_PADDING

        self.passed_total = 0
        self.avoided = 0
        self.hits = 0
        self.finish_timer = 0
        self.minigame_score = 0

        self.petals = [
            {
                "x": random.uniform(0, GAME_W), "y": random.uniform(0, GAME_H),
                "speed": random.uniform(1.0, 2.6), "wind": random.uniform(0.5, 1.2),
                "phase": random.uniform(0, 6.28), "size": random.randint(5, 9),
            }
            for _ in range(PETAL_COUNT)
        ]

    def _current_line_text(self):
        return self.story_scenes[self.scene_index]["lines"][self.dialogue_index][1]

    def _restart_typing(self):
        self.visible_chars = 0
        self.type_elapsed_ms = 0

    def _start_post_story(self, score):
        self.affection = score
        self.seat_row = score_to_row(score)
        seat_part = SEAT_SCENES[self.seat_row]
        self.story_scenes = ARRIVE_SCENES + seat_part + EPILOGUE
        self.scene_index = 0
        self.dialogue_index = 0
        self._restart_typing()
        self.phase = "post_story"

    def _enter_seat_result(self):
        if self.state is not None:
            self.state.apply_affection(
                WEEK6_EVENT,
                self.affection,
                row=self.seat_row,
                avoided=self.avoided,
            )
        self.result_tick = 0
        self.phase = "seat_result"

    def _story_next(self):
        line_text = self._current_line_text()
        if self.visible_chars < len(line_text):
            self.visible_chars = len(line_text)
            self.type_elapsed_ms = 0
            return

        lines = self.story_scenes[self.scene_index]["lines"]
        if self.dialogue_index + 1 < len(lines):
            self.dialogue_index += 1
            self._restart_typing()
        elif self.scene_index + 1 < len(self.story_scenes):
            self.scene_index += 1
            self.dialogue_index = 0
            self._restart_typing()
        else:
            if self.phase == "prologue":
                if TEST_SCORE is not None:
                    self._start_post_story(TEST_SCORE)
                else:
                    self.reset_minigame()
                    self.phase = "game_start"
            elif self.phase == "post_story":
                self._enter_seat_result()

    def _story_prev(self):
        if self.dialogue_index > 0:
            self.dialogue_index -= 1
            self._restart_typing()
        elif self.scene_index > 0:
            self.scene_index -= 1
            self.dialogue_index = len(self.story_scenes[self.scene_index]["lines"]) - 1
            self._restart_typing()

    # ── 입력 처리 (main.py 연동) ──
    def handle_event(self, event):
        clicked = event.type == pygame.MOUSEBUTTONDOWN and event.button == 1
        key = event.key if event.type == pygame.KEYDOWN else None

        if self.phase in ("prologue", "post_story"):
            if key in (pygame.K_RETURN, pygame.K_SPACE, pygame.K_RIGHT):
                self._story_next()
            elif key == pygame.K_LEFT:
                self._story_prev()
            elif clicked:
                if self.buttons["next"].collidepoint(event.pos):
                    self._story_next()
                elif self.buttons["previous"].collidepoint(event.pos):
                    self._story_prev()

        elif self.phase == "game_start":
            if key in (pygame.K_SPACE, pygame.K_UP, pygame.K_RETURN):
                self.phase = "game_play"
                self._start_bgm()
            elif clicked and self.buttons["start_game"].collidepoint(event.pos):
                self.phase = "game_play"
                self._start_bgm()

        elif self.phase == "game_play":
            if key in (pygame.K_SPACE, pygame.K_UP):
                if self.jump_count < MAX_JUMPS:
                    self.vel_y = -JUMP_POWER
                    self.jump_count += 1

        elif self.phase == "game_result":
            if key == pygame.K_r or (clicked and self.buttons["retry_game"].collidepoint(event.pos)):
                self.reset_minigame()
                self.phase = "game_play"
                self._start_bgm()
            elif key in (pygame.K_RETURN, pygame.K_SPACE) or (clicked and self.buttons["to_classroom"].collidepoint(event.pos)):
                self._start_post_story(self.minigame_score)

        elif self.phase == "seat_result":
            if self.result_tick > 20:
                if key in (pygame.K_RETURN, pygame.K_SPACE) or (clicked and self.buttons["finish_week"].collidepoint(event.pos)):
                    return "complete"

        return None

    def _on_ground(self):
        return self.y >= GROUND_Y

    def _update_player(self):
        self.vel_y += GRAVITY
        self.y += self.vel_y
        if self.y >= GROUND_Y:
            self.y = GROUND_Y
            self.vel_y = 0
            self.jump_count = 0
        if self.invincible > 0:
            self.invincible -= 1

    def _player_hitbox(self):
        box = pygame.Rect(0, 0, 40, 95)
        box.midbottom = (self.player_cx, int(self.y))
        return box

    def _obstacle_rect(self, ob):
        return pygame.Rect(int(ob["wx"] - self.world_x), GROUND_Y - ob["h"], ob["w"], ob["h"])

    def _obstacle_hurt_rect(self, ob):
        rect = self._obstacle_rect(ob)
        hurt = rect.inflate(-int(rect.w * 0.25), -int(rect.h * 0.2))
        hurt.bottom = rect.bottom
        return hurt

    def _update_obstacles(self):
        hitbox = self._player_hitbox()
        for ob in self.obstacles:
            rect = self._obstacle_rect(ob)
            if not ob["hit"] and self.invincible == 0 and hitbox.colliderect(self._obstacle_hurt_rect(ob)):
                ob["hit"] = True
                self.hits += 1
                self.invincible = 70
            if not ob["passed"] and rect.right < hitbox.left:
                ob["passed"] = True
                self.passed_total += 1
                if not ob["hit"]:
                    self.avoided += 1

    def _update_petals(self):
        run_boost = SCROLL_SPEED * 0.5 if self.phase == "game_play" else 1
        for p in self.petals:
            p["y"] += p["speed"]
            p["x"] -= p["wind"] * run_boost + math.sin(self.tick * 0.05 + p["phase"]) * 0.6
            if p["y"] > GAME_H or p["x"] < -20:
                p["y"] = random.uniform(-30, 0)
                p["x"] = random.uniform(0, GAME_W + 200)

    def update(self, elapsed_ms):
        if self.phase in ("prologue", "post_story"):
            total = len(self._current_line_text())
            if self.visible_chars < total:
                self.type_elapsed_ms += elapsed_ms
                added = self.type_elapsed_ms // TYPE_INTERVAL_MS
                if added:
                    self.visible_chars = min(total, self.visible_chars + added)
                    self.type_elapsed_ms %= TYPE_INTERVAL_MS
            return

        if self.phase == "seat_result":
            self.result_tick += 1
            return

        self.tick += 1
        self._update_petals()
        if self.phase == "game_play":
            self.world_x += SCROLL_SPEED
            self._update_player()
            self._update_obstacles()
            if self.world_x >= self.end_x:
                self.world_x = self.end_x
                self.phase = "game_finish"
        elif self.phase == "game_finish":
            self._update_player()
            if self.player_cx < DOOR_X:
                self.player_cx += 5
            else:
                self.finish_timer += 1
                if self.finish_timer > 60:
                    self.minigame_score = calc_score(self.avoided)
                    self.phase = "game_result"
                    self._stop_bgm()

    def draw(self, screen):
        mouse = pygame.mouse.get_pos()
        if self.phase in ("prologue", "post_story"):
            self._draw_story(screen, mouse)
        elif self.phase == "seat_result":
            self._draw_seat_result(screen, mouse)
        else:
            self._draw_minigame(screen, mouse)

    def _draw_story(self, screen, mouse):
        scene = self.story_scenes[self.scene_index]
        speaker, line = scene["lines"][self.dialogue_index]

        img = self._get_story_image(scene.get("bg", ""))
        if img:
            screen.blit(img, (0, 0))
        else:
            pygame.draw.rect(screen, (38, 44, 68), (0, 0, SCREEN_W, ART_H))
            draw_text_outlined(screen, self.fonts["large"], scene["title"], (SCREEN_W // 2, ART_H // 2 - 15), GOLD, center=True)
            draw_text(screen, self.fonts["small"], f"(assets/{scene.get('bg', '')} 이미지를 넣으면 표시됩니다)", (SCREEN_W // 2, ART_H // 2 + 35), MUTED, center=True)

        
        self.skin.draw_panel(screen, (28, 24, 135, 46), radius=12)
        draw_text(screen, self.fonts["medium"], "6주차", (95, 45), GOLD, center=True)

        
        pygame.draw.rect(screen, DARK, (0, ART_H, SCREEN_W, SCREEN_H - ART_H))
        pygame.draw.line(screen, GOLD, (0, ART_H), (SCREEN_W, ART_H), 3)

        self.skin.draw_panel(screen, (44, 495, 1192, 144))
        tag = self.skin.nameplate(speaker, self.fonts["medium"])
        screen.blit(tag, (65, 495 - tag.get_height() // 2))
        draw_text(screen, self.fonts["small"], f"대사 {self.dialogue_index + 1}/{len(scene['lines'])}", (1100, 518), MUTED)

        for idx, wrapped in enumerate(wrap_text(line[:self.visible_chars], self.fonts["body"], 1100)):
            draw_text_outlined(screen, self.fonts["body"], wrapped, (69, 530 + idx * 39))

        if self.visible_chars >= len(line):
            draw_next_arrow(screen, 1200, 610, pygame.time.get_ticks())

        draw_text(screen, self.fonts["small"], "Enter / 다음 : 문장 완성 → 다음 대사", (54, 670), MUTED)
        self.skin.draw_button(screen, self.buttons["previous"], "◀ 이전", self.fonts["medium"], mouse)
        self.skin.draw_button(screen, self.buttons["next"], "다음 ▶", self.fonts["medium"], mouse, primary=True)

    def _draw_minigame_bg(self):
        progress = min(self.world_x / self.end_x, 1.0)
        count = len(self.bg_frames)
        pos = progress * (count - 1)
        a = int(pos)
        b = min(a + 1, count - 1)
        local = pos - a

        zoom = 1 + BG_ZOOM * local
        if zoom > 1.001:
            size = (int(GAME_W * zoom), int(GAME_H * zoom))
            scaled = pygame.transform.smoothscale(self.bg_frames[a], size)
            self.canvas.blit(scaled, (-(size[0] - GAME_W) // 2, -(size[1] - GAME_H)))
        else:
            self.canvas.blit(self.bg_frames[a], (0, 0))

        t = (local - (1 - BG_BLEND)) / BG_BLEND
        if b != a and t > 0:
            self.bg_frames[b].set_alpha(int(min(t, 1.0) * 255))
            self.canvas.blit(self.bg_frames[b], (0, 0))

    def _current_sprite(self):
        if self.phase in ("game_start", "game_result") or (self.phase == "game_finish" and self.player_cx >= DOOR_X):
            return self.idle_img
        if not self._on_ground():
            return self.jump_img
        return self.run_imgs[(self.tick // RUN_ANIM_SPEED) % len(self.run_imgs)]

    def _draw_minigame(self, screen, mouse):
        self._draw_minigame_bg()
        for p in self.petals:
            pygame.draw.ellipse(
                self.canvas, (255, 196, 215),
                (int(p["x"]), int(p["y"]), p["size"], max(3, p["size"] - 3)),
            )

        if self.phase != "game_start":
            for ob in self.obstacles:
                rect = self._obstacle_rect(ob)
                if rect.right > 0 and rect.x < GAME_W:
                    self.canvas.blit(ob["img"], (rect.x, rect.y + 4))

        if not (self.invincible > 0 and (self.invincible // 4) % 2 == 0):
            img = self._current_sprite()
            self.canvas.blit(img, img.get_rect(midbottom=(self.player_cx, int(self.y) + 6)))

        
        if self.phase in ("game_play", "game_finish"):
            panel = pygame.Surface((275, 74), pygame.SRCALPHA)
            pygame.draw.rect(panel, (20, 20, 40, 140), panel.get_rect(), border_radius=12)
            self.canvas.blit(panel, (14, 12))
            self._draw_canvas_text(f"피한 장애물  {self.avoided} / {TOTAL_OBSTACLES}", 23, (255, 255, 255), topleft=(26, 20))
            self._draw_canvas_text(f"부딪힘  {self.hits}", 20, (255, 170, 170), topleft=(26, 52))

            bar_w, bar_x, bar_y = 300, (GAME_W - 300) // 2 + 10, 24
            pygame.draw.rect(self.canvas, (30, 30, 50), (bar_x - 3, bar_y - 3, bar_w + 6, 26), border_radius=13)
            fill = int(bar_w * min(self.world_x / self.end_x, 1.0))
            if fill > 0:
                pygame.draw.rect(self.canvas, (255, 255, 255), (bar_x, bar_y, fill, 20), border_radius=10)
            icon = self.run_imgs[(self.tick // RUN_ANIM_SPEED) % len(self.run_imgs)]
            icon = pygame.transform.smoothscale(icon, (max(1, int(icon.get_width() * 36 / icon.get_height())), 36))
            self.canvas.blit(icon, icon.get_rect(center=(bar_x + fill, bar_y + 10)))
            self._draw_canvas_text("이공관", 18, (255, 255, 255), topleft=(bar_x + bar_w - 48, bar_y + 28))

        screen.blit(pygame.transform.smoothscale(self.canvas, screen.get_size()), (0, 0))

        
        if self.phase == "game_start":
            shade = pygame.Surface(screen.get_size(), pygame.SRCALPHA)
            shade.fill((12, 16, 31, 165))
            screen.blit(shade, (0, 0))
            self.skin.draw_panel(screen, (260, 145, 760, 445))
            draw_text_outlined(screen, self.fonts["large"], "6주차 · 이공관을 향해 달려라!", (640, 220), GOLD, center=True)
            draw_text_outlined(screen, self.fonts["medium"], "스페이스 / ↑ : 점프  (공중에서 한 번 더 누르면 2단 점프)", (640, 315), CREAM, center=True, width=1, shadow=False)
            draw_text_outlined(screen, self.fonts["medium"], "장애물 20개를 피해 이공관까지 무사히 도착하자!", (640, 370), MUTED, center=True, width=1, shadow=False)
            draw_text_outlined(screen, self.fonts["small"], "피한 개수에 따라 강의실 자리와 호감도가 결정돼요 (+5 ~ +20점)", (640, 425), GOLD, center=True, width=1, shadow=False)
            self.skin.draw_button(screen, self.buttons["start_game"], "달리기 시작! (Space)", self.fonts["body"], mouse, primary=True)

        elif self.phase == "game_result":
            shade = pygame.Surface(screen.get_size(), pygame.SRCALPHA)
            shade.fill((12, 16, 31, 185))
            screen.blit(shade, (0, 0))
            self.skin.draw_panel(screen, (260, 130, 760, 480))
            draw_text_outlined(screen, self.fonts["large"], "이공관 도착!", (640, 205), GOLD, center=True)
            draw_text_outlined(screen, self.fonts["body"], f"피한 장애물 : {self.avoided} / {TOTAL_OBSTACLES}", (640, 305), CREAM, center=True)
            draw_text_outlined(screen, self.fonts["large"], f"획득 점수 : {self.minigame_score}점", (640, 395), GOLD, center=True)
            self.skin.draw_button(screen, self.buttons["retry_game"], "다시 하기 (R)", self.fonts["medium"], mouse)
            self.skin.draw_button(screen, self.buttons["to_classroom"], "강의실로 가기  ▶", self.fonts["medium"], mouse, primary=True)

    def _draw_seat_result(self, screen, mouse):
        """강의실 좌석표와 최종 획득 호감도 결과 화면 (1280x720)."""
        screen.fill(DARK)
        self.skin.draw_panel(screen, (28, 24, 240, 46), radius=12)
        draw_text(screen, self.fonts["medium"], "6주차 · 자리 결과", (148, 45), GOLD, center=True)

        self.skin.draw_panel(screen, (60, 110, 690, 540))
        seat_w, seat_h, gap_x, gap_y, aisle = 76, 48, 16, 28, 44
        grid_w = SEAT_COLS * seat_w + (SEAT_COLS - 1) * gap_x + aisle
        x0 = 60 + (690 - grid_w) // 2 + 25
        y0 = 300

        board = pygame.Rect(x0, 150, grid_w, 44)
        pygame.draw.rect(screen, (46, 92, 70), board, border_radius=8)
        pygame.draw.rect(screen, (140, 110, 80), board, 4, border_radius=8)
        draw_text(screen, self.fonts["medium"], "칠판", board.center, (235, 245, 235), center=True)

        desk = pygame.Rect(0, 0, 130, 34)
        desk.center = (board.centerx, 228)
        pygame.draw.rect(screen, (150, 110, 75), desk, border_radius=8)
        draw_text(screen, self.fonts["small"], "교탁", desk.center, (255, 240, 220), center=True)

        glow = 150 + int(105 * abs(((self.result_tick % 60) / 30) - 1))
        for r in range(SEAT_ROWS):
            y = y0 + r * (seat_h + gap_y)
            draw_text(screen, self.fonts["small"], f"{r + 1}줄", (x0 - 42, y + seat_h // 2), MUTED, center=True)
            for c in range(SEAT_COLS):
                x = x0 + c * (seat_w + gap_x) + (aisle if c >= SEAT_COLS // 2 else 0)
                rect = pygame.Rect(x, y, seat_w, seat_h)
                if r + 1 == self.seat_row and c == MY_COL:
                    pygame.draw.rect(screen, (255, glow, 70), rect.inflate(10, 10), border_radius=12)
                    draw_text_outlined(screen, self.fonts["medium"], "나", rect.center, CREAM, center=True, width=1, shadow=False)
                else:
                    pygame.draw.rect(screen, (72, 82, 116), rect, border_radius=10)

        
        self.skin.draw_panel(screen, (790, 190, 430, 340))
        cx = 790 + 215
        draw_text(screen, self.fonts["medium"], "오늘 앉은 자리", (cx, 245), MUTED, center=True)
        draw_text_outlined(screen, self.fonts["body"], ROW_NAMES[self.seat_row], (cx, 295), CREAM, center=True)
        pygame.draw.line(screen, GOLD, (840, 345), (1170, 345), 2)
        draw_text(screen, self.fonts["medium"], "획득 호감도", (cx, 390), (255, 175, 200), center=True)
        draw_text_outlined(screen, self.fonts["large"], f"+{self.affection}점", (cx, 455), GOLD, center=True)

        self.skin.draw_button(screen, self.buttons["finish_week"], "다음 이야기로  ▶", self.fonts["medium"], mouse, primary=True)

if __name__ == "__main__":
    pygame.init()
    screen = pygame.display.set_mode((SCREEN_W, SCREEN_H), pygame.SCALED)
    pygame.display.set_caption("6주차 단독 테스트 - 이공관을 향해 달려라!")
    clock = pygame.time.Clock()

    game = Week6()
    running = True
    while running:
        elapsed_ms = clock.tick(FPS)
        for event in pygame.event.get():
            if event.type == pygame.QUIT or (event.type == pygame.KEYDOWN and event.key == pygame.K_ESCAPE):
                running = False
            elif game.handle_event(event) == "complete":
                print(f"[6주차 완료] 자리={game.seat_row}줄, 호감도=+{game.affection}")
                running = False
        game.update(elapsed_ms)
        game.draw(screen)
        pygame.display.flip()

    pygame.quit()
#ai 활용 끝