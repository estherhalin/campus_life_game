# ai활용 시작
"""
15주차 에피소드: 운명의 기말고사 (오류 코드 수정 시험)
- 메인 연동: main.py가 Week15 클래스를 불러와 실행 (MODE = "game")
- 단독 테스트: python week15.py
"""
import ast
import math
import os
from pathlib import Path

import pygame
from ui_skin import UISkin, draw_text_outlined, draw_next_arrow  # ai활용 끝

MODE = "game"
TITLE = "운명의 기말고사"

# ──────────────────────────────────────────────
# 1. 기본 설정
# ──────────────────────────────────────────────
ROOT = Path(__file__).resolve().parent  # ai활용 시작
IMAGE_DIRS = (ROOT / "assets", ROOT / "week15_assets")

W, H, ART_H = 1280, 720, 470
TYPE_INTERVAL_MS = 35  # ai활용 끝
TIME_LIMIT = 180000          # 제한 시간 180초
EXAM_EVENT = "week15_exam"   # 호감도 기록용 이벤트 이름 (한 번만 반영됨)

NAVY = (23, 29, 49)
PANEL = (35, 43, 68)
BUTTON = (49, 58, 83)
GOLD = (241, 209, 157)
CREAM = (251, 248, 241)
GRAY = (165, 175, 195)
GREEN = (105, 205, 160)
RED = (240, 110, 110)
BLACK = (15, 20, 35)
BLUE = (120, 175, 255)

# ──────────────────────────────────────────────
# 2. 스토리 대사
# ──────────────────────────────────────────────
STORY = [
    [
        ("내레이션", "어느덧 15주차. 드디어 기말고사 전날이 찾아왔다."),
        ("나", "중간고사는 망쳤지만... 기말고사만큼은 절대 포기할 수 없어!"),
        ("나", "오늘은 파이썬 오류 코드 수정 문제를 집중적으로 공부해야겠다."),
    ],
    [
        ("내레이션", "기말고사 당일, 강의실 앞에서 친구를 만났다."),
        ("친구", "이번 시험은 잘못된 코드를 직접 수정하는 시험이래!"),
        ("나", "밤새 공부했으니까 이번에는 잘할 수 있을 거야!"),
        ("친구", "좋아! 우리 둘 다 A+ 받는 거야!"),
    ],
    [
        ("최웅 교수님", "지금부터 파이썬 응용 기말고사를 시작하겠습니다."),
        ("최웅 교수님", "시험은 총 5문제이며 제한 시간은 180초입니다."),
        ("최웅 교수님", "잘못된 코드를 찾아 정상적으로 작동하도록 수정하세요."),
        ("최웅 교수님", "문제당 20점이며 총점은 100점입니다."),
    ],
    [
        ("내레이션", "시험지가 배부되었다. 심장이 빠르게 뛰기 시작했다."),
        ("나", "변수, 리스트, 조건문, 반복문, 함수..."),
        ("나", "긴장하지 말자. 지금까지 열심히 공부했잖아!"),
        ("나", "이번에는 반드시 좋은 성적을 받겠어!"),
    ],
]

# ──────────────────────────────────────────────
# 3. 시험 문제 (항상 같은 순서로 5문제)
# ──────────────────────────────────────────────
QUESTION_BANK = [
    {
        "level": 1,
        "title": "변수명 오류",
        "description": "변수에 저장된 100을 출력하세요.",
        "bad_code": "score = 100\nprint(socre)",
        "answers": [
            "score = 100\nprint(score)",
            "socre = 100\nprint(socre)",
        ],
        "hint": "변수 이름의 철자가 서로 일치하는지 확인하세요.",
    },
    {
        "level": 1,
        "title": "리스트 메서드 오류",
        "description": "리스트의 마지막에 40을 추가하세요.",
        "bad_code": "a = [10, 20, 30]\na.add(40)\nprint(a)",
        "answers": [
            "a = [10, 20, 30]\na.append(40)\nprint(a)",
            "a = [10, 20, 30]\na.extend([40])\nprint(a)",
            "a = [10, 20, 30]\na += [40]\nprint(a)",
        ],
        "hint": "리스트의 마지막에 값을 추가하는 메서드를 생각하세요.",
    },
    {
        "level": 2,
        "title": "조건문 논리 오류",
        "description": "60점 이상이면 Pass가 출력되도록 수정하세요.",
        "bad_code": 'score = 80\n\nif score <= 60:\n    print("Pass")\nelse:\n    print("Fail")',
        "answers": [
            'score = 80\n\nif score >= 60:\n    print("Pass")\nelse:\n    print("Fail")',
            'score = 80\n\nif 60 <= score:\n    print("Pass")\nelse:\n    print("Fail")',
        ],
        "hint": "60점 이상이라는 조건에 맞는 비교 연산자를 사용하세요.",
    },
    {
        "level": 2,
        "title": "반복문 횟수 오류",
        "description": "Hello가 정확히 5번 출력되도록 수정하세요.",
        "bad_code": 'for i in range(4):\n    print("Hello")',
        "answers": [
            'for i in range(5):\n    print("Hello")',
            'for i in range(1, 6):\n    print("Hello")',
            'for i in range(0, 5):\n    print("Hello")',
        ],
        "hint": "range에 지정된 반복 횟수를 확인하세요.",
    },
    {
        "level": 2,
        "title": "함수 계산 오류",
        "description": "함수를 이용하여 두 숫자의 합인 30을 출력하세요.",
        "bad_code": "def add(a, b):\n    return a - b\n\nprint(add(10, 20))",
        "answers": [
            "def add(a, b):\n    return a + b\n\nprint(add(10, 20))",
            "def add(a, b):\n    return b + a\n\nprint(add(10, 20))",
        ],
        "hint": "두 숫자를 더하려면 어떤 연산자를 사용해야 할까요?",
    },
]
QUESTION_COUNT = len(QUESTION_BANK)
LEVEL_NAMES = {1: "초급", 2: "초급 심화"}

# 점수 구간별 결과: (최소 점수, 결과 이미지 번호, 호감도 변화, 내 대사, 교수님 대사)
RESULTS = (
    (100, 100, 20, "해냈다! 모든 오류를 완벽하게 수정했어!", "정말 훌륭합니다. 파이썬을 제대로 이해했군요!"),
    (80, 80, 15, "좋았어! 이번 기말고사는 성공적이야!", "아주 좋은 결과입니다. 수고했어요."),
    (60, 60, 5, "휴... 그래도 나쁘지 않은 점수야.", "조금만 더 복습하면 훨씬 잘할 수 있겠군요."),
    (40, 40, -5, "아... 오류를 조금만 더 확인할걸...", "아쉬운 결과군요. 부족한 부분을 복습하세요."),
    (0, 0, -10, "안 돼... 기말고사마저 망쳐 버렸어...", "기초부터 다시 공부할 필요가 있겠군요."),
)


# ──────────────────────────────────────────────
# 4. 도우미 함수
# ──────────────────────────────────────────────
def find_font_path():  # ai활용 시작
    for name in ("malgungothic", "malgun gothic", "nanumgothic", "notosanscjkkr", "applegothic"):
        found = pygame.font.match_font(name)
        if found:
            return found
    if os.name == "nt":
        path = Path(os.environ.get("WINDIR", "C:/Windows")) / "Fonts" / "malgun.ttf"
        if path.exists():
            return str(path)
    return None


def blit_text(surface, font, content, xy, color=CREAM, center=False):
    image = font.render(str(content), True, color)
    rect = image.get_rect(center=xy) if center else image.get_rect(topleft=xy)
    surface.blit(image, rect)


def draw_box(surface, rect, color=PANEL, border=GOLD, radius=10):
    pygame.draw.rect(surface, color, rect, border_radius=radius)
    if border is not None:
        pygame.draw.rect(surface, border, rect, width=2, border_radius=radius)


def wrap_text(content, font, max_width):
    lines, line = [], ""
    for char in content:
        if font.size(line + char)[0] > max_width and line:
            lines.append(line)
            line = char
        else:
            line += char
    if line:
        lines.append(line)
    return lines


def find_week15_images():
    """assets 폴더(와 week15_assets 폴더)에서 week15_로 시작하는 이미지를 확장자와 상관없이 찾는다."""
    found = {}
    for folder in IMAGE_DIRS:
        if not folder.is_dir():
            continue
        for file in folder.glob("week15_*"):
            if file.is_file() and file.suffix.lower() in (".jpg", ".jpeg", ".png", ".webp", ".bmp"):
                found.setdefault(file.stem.lower(), file)
    return found


# ──────────────────────────────────────────────
# 5. 안전한 코드 채점 (코드를 실행하지 않고 구조만 비교)
# ──────────────────────────────────────────────
def normalize_code(code):
    try:
        return ast.dump(ast.parse(code.strip()), include_attributes=False)
    except (SyntaxError, ValueError, RecursionError):
        return None


def check_answer(user_code, question):
    user_ast = normalize_code(user_code)
    if user_ast is None:
        return False
    return any(user_ast == normalize_code(answer) for answer in question["answers"])


def is_unchanged(user_code, question):
    return not user_code.strip() or user_code.strip() == question["bad_code"].strip()


# ──────────────────────────────────────────────
# 6. 코드 편집기
# ──────────────────────────────────────────────
class CodeEditor:
    MAX_LENGTH = 3000

    def __init__(self, rect, fonts):
        self.rect = pygame.Rect(rect)
        self.fonts = fonts
        self.content = ""
        self.cursor = 0
        self.line_height = 29
        self.scroll = 0

    def visible_rows(self):
        return max(1, (self.rect.height - 20) // self.line_height)

    def set_content(self, content):
        self.content = content
        self.cursor = len(content)
        self.scroll = 0
        self.ensure_visible()

    def insert(self, value):
        if len(self.content) + len(value) > self.MAX_LENGTH:
            return
        self.content = self.content[:self.cursor] + value + self.content[self.cursor:]
        self.cursor += len(value)
        self.ensure_visible()

    def cursor_position(self):
        before = self.content[:self.cursor]
        return before.count("\n"), len(before.split("\n")[-1])

    def move_vertical(self, direction):
        lines = self.content.split("\n")
        row, col = self.cursor_position()
        target = max(0, min(len(lines) - 1, row + direction))
        self.cursor = sum(len(line) + 1 for line in lines[:target]) + min(col, len(lines[target]))

    def ensure_visible(self):
        row, _ = self.cursor_position()
        visible = self.visible_rows()
        if row < self.scroll:
            self.scroll = row
        elif row >= self.scroll + visible:
            self.scroll = row - visible + 1
        max_scroll = max(0, len(self.content.split("\n")) - visible)
        self.scroll = max(0, min(self.scroll, max_scroll))

    def click(self, pos):
        if not self.rect.collidepoint(pos):
            return
        lines = self.content.split("\n")
        row = (pos[1] - self.rect.y - 10) // self.line_height + self.scroll
        row = max(0, min(len(lines) - 1, row))
        relative_x = pos[0] - self.rect.x - 55
        line = lines[row]
        col = len(line)
        code_font = self.fonts["code"]
        for i in range(len(line)):
            left = code_font.size(line[:i])[0]
            right = code_font.size(line[:i + 1])[0]
            if relative_x < (left + right) / 2:
                col = i
                break
        self.cursor = sum(len(item) + 1 for item in lines[:row]) + col
        self.ensure_visible()

    def handle_event(self, event):
        if event.type == pygame.MOUSEBUTTONDOWN and event.button == 1:
            self.click(event.pos)
            return

        if event.type == pygame.MOUSEWHEEL:
            if self.rect.collidepoint(pygame.mouse.get_pos()):
                max_scroll = max(0, len(self.content.split("\n")) - self.visible_rows())
                self.scroll = max(0, min(max_scroll, self.scroll - event.y))
            return

        if event.type == pygame.TEXTINPUT:
            if not pygame.key.get_mods() & pygame.KMOD_CTRL:
                self.insert(event.text)
            return

        if event.type != pygame.KEYDOWN:
            return

        if event.key == pygame.K_BACKSPACE:
            if self.cursor > 0:
                self.content = self.content[:self.cursor - 1] + self.content[self.cursor:]
                self.cursor -= 1
        elif event.key == pygame.K_DELETE:
            self.content = self.content[:self.cursor] + self.content[self.cursor + 1:]
        elif event.key == pygame.K_LEFT:
            self.cursor = max(0, self.cursor - 1)
        elif event.key == pygame.K_RIGHT:
            self.cursor = min(len(self.content), self.cursor + 1)
        elif event.key == pygame.K_UP:
            self.move_vertical(-1)
        elif event.key == pygame.K_DOWN:
            self.move_vertical(1)
        elif event.key == pygame.K_HOME:
            self.cursor -= self.cursor_position()[1]
        elif event.key == pygame.K_END:
            end = self.content.find("\n", self.cursor)
            self.cursor = len(self.content) if end == -1 else end
        elif event.key == pygame.K_TAB:
            self.insert("    ")
        elif event.key in (pygame.K_RETURN, pygame.K_KP_ENTER):
            current_line = self.content[:self.cursor].split("\n")[-1]
            indent = len(current_line) - len(current_line.lstrip(" "))
            if current_line.rstrip().endswith(":"):
                indent += 4
            self.insert("\n" + " " * indent)
        self.ensure_visible()

    def draw(self, surface):
        draw_box(surface, self.rect, BLACK, GOLD)
        old_clip = surface.get_clip()
        surface.set_clip(self.rect.inflate(-10, -10))

        lines = self.content.split("\n")
        for index in range(self.scroll, len(lines)):
            y = self.rect.y + 10 + (index - self.scroll) * self.line_height
            if y >= self.rect.bottom:
                break
            blit_text(surface, self.fonts["small"], index + 1, (self.rect.x + 12, y), GRAY)
            blit_text(surface, self.fonts["code"], lines[index], (self.rect.x + 55, y), CREAM)

        if pygame.time.get_ticks() % 1000 < 500:   # 깜빡이는 커서
            row, col = self.cursor_position()
            x = self.rect.x + 55 + self.fonts["code"].size(lines[row][:col])[0]
            y = self.rect.y + 10 + (row - self.scroll) * self.line_height
            pygame.draw.line(surface, GOLD, (x, y), (x, y + 26), 2)

        surface.set_clip(old_clip)


# ──────────────────────────────────────────────
# 7. 15주차 게임 본체
# ──────────────────────────────────────────────
class Week15:
    def __init__(self, state, fonts, load_image=None):
        self.state = state
        self.base_fonts = fonts          # main.py에서 받은 공통 폰트 (대화창용)
        self.skin = UISkin()

        font_path = find_font_path()
        self.fonts = {
            "tiny": pygame.font.Font(font_path, 15),
            "small": pygame.font.Font(font_path, 18),
            "medium": pygame.font.Font(font_path, 24),
            "large": pygame.font.Font(font_path, 32),
            "title": pygame.font.Font(font_path, 38),
            "score": pygame.font.Font(font_path, 54),
            "code": pygame.font.SysFont("consolas", 23),
        }
        self.original_fonts = {}         # 원본 코드 표시용 폰트 (크기별로 한 번만 생성)

        found = find_week15_images()
        self.story_images = [self._image(found, f"week15_scene_{i:02}") for i in range(1, len(STORY) + 1)]
        self.result_images = {key: self._image(found, f"week15_result_{key:02}") for _, key, *_ in RESULTS}

        self.editor = CodeEditor((45, 350, 875, 220), self.fonts)

        self.buttons = {
            "next": pygame.Rect(1060, 653, 174, 51),      # main.py 스토리 주차와 같은 위치
            "prev_q": pygame.Rect(45, 650, 160, 48),
            "next_q": pygame.Rect(220, 650, 160, 48),
            "hint": pygame.Rect(395, 650, 140, 48),
            "reset_code": pygame.Rect(550, 650, 165, 48),
            "submit": pygame.Rect(970, 650, 265, 48),
            "yes": pygame.Rect(430, 400, 190, 55),
            "no": pygame.Rect(660, 400, 190, 55),
            "retry": pygame.Rect(760, 650, 220, 48),
            "exit": pygame.Rect(1000, 650, 230, 48),
        }
        self.number_rects = [
            pygame.Rect(980 + (i % 2) * 125, 235 + (i // 2) * 65, 110, 52)
            for i in range(QUESTION_COUNT)
        ]

        self.phase = "story"   # story -> exam -> result
        self.scene_index = 0
        self.dialogue_index = 0
        self.dialogue_elapsed = 0
        self.reset_exam_state()

    # ── 이미지 ──
    def _image(self, found, stem):
        path = found.get(stem)
        if path is not None:
            try:
                return pygame.transform.smoothscale(pygame.image.load(str(path)).convert(), (W, ART_H))
            except (pygame.error, OSError):
                pass
        # 이미지가 없어도 게임이 멈추지 않도록 안내 화면을 대신 만든다
        image = pygame.Surface((W, ART_H))
        image.fill(PANEL)
        blit_text(image, self.fonts["large"], "15주차 - 운명의 기말고사", (W // 2, 190), GOLD, center=True)
        blit_text(image, self.fonts["medium"], f"assets/{stem}.png(.jpg) 이미지를 넣으면 표시됩니다", (W // 2, 250), CREAM, center=True)
        return image

    # ── 호감도 ──
    def current_affection(self):
        return self.state.professor_affection

    def already_recorded(self):
        return EXAM_EVENT in self.state.completed_events

    # ── 상태 초기화 ──
    def reset_exam_state(self):
        self.answers = [q["bad_code"] for q in QUESTION_BANK]
        self.current_question = 0
        self.hints_used = set()
        self.show_hint = False
        self.confirm_submit = False
        self.auto_submitted = False
        self.start_time = 0
        self.remaining_ms = TIME_LIMIT

        # main.py는 week 객체의 `score` 속성을 호감도에 그대로 더하므로, 시험 점수는 다른 이름으로 둔다
        self.exam_score = 0
        self.correct_count = 0
        self.wrong_count = 0
        self.unanswered_count = 0
        self.used_seconds = 0
        self.result = RESULTS[-1]
        self.affection_before = self.current_affection()
        self.affection_after = self.affection_before
        self.affection_change = 0

    def on_exit(self):
        """시험을 끝내거나 나갈 때 키 입력 설정을 원래대로 돌려 놓는다."""
        pygame.key.stop_text_input()
        pygame.key.set_repeat()

    # ── 스토리 ──
    def current_line(self):
        return STORY[self.scene_index][self.dialogue_index]

    def advance_story(self):
        full_time = len(self.current_line()[1]) * TYPE_INTERVAL_MS
        if self.dialogue_elapsed < full_time:
            self.dialogue_elapsed = full_time
            return
        self.dialogue_elapsed = 0
        if self.dialogue_index + 1 < len(STORY[self.scene_index]):
            self.dialogue_index += 1
        elif self.scene_index + 1 < len(STORY):
            self.scene_index += 1
            self.dialogue_index = 0
        else:
            self.start_exam()

    # ── 시험 ──
    def start_exam(self):
        self.reset_exam_state()
        self.editor.set_content(self.answers[0])
        self.start_time = pygame.time.get_ticks()
        self.phase = "exam"
        pygame.key.start_text_input()
        pygame.key.set_repeat(400, 40)

    def save_answer(self):
        self.answers[self.current_question] = self.editor.content

    def change_question(self, index):
        if not 0 <= index < QUESTION_COUNT:
            return
        self.save_answer()
        self.current_question = index
        self.editor.set_content(self.answers[index])
        self.show_hint = False

    def edited_count(self):
        return sum(not is_unchanged(answer, q) for answer, q in zip(self.answers, QUESTION_BANK))

    def finish_exam(self, auto=False):
        if self.phase != "exam":
            return
        self.save_answer()
        self.on_exit()
        self.auto_submitted = auto
        self.confirm_submit = False

        self.correct_count = self.wrong_count = self.unanswered_count = 0
        for answer, q in zip(self.answers, QUESTION_BANK):
            if is_unchanged(answer, q):
                self.unanswered_count += 1
            elif check_answer(answer, q):
                self.correct_count += 1
            else:
                self.wrong_count += 1

        self.exam_score = self.correct_count * (100 // QUESTION_COUNT)
        elapsed = pygame.time.get_ticks() - self.start_time
        self.used_seconds = min(TIME_LIMIT // 1000, math.ceil(elapsed / 1000))

        self.result = next(r for r in RESULTS if self.exam_score >= r[0])
        self.affection_before = self.current_affection()
        gain = self.correct_count * 5        # 한 문제당 5점, 5문제 다 맞히면 +25
        if self.already_recorded():
            # 이미 한 번 반영된 시험이면 (다시 플레이 등) 호감도는 바뀌지 않는다
            self.affection_after = self.affection_before
        else:
            self.affection_after = min(100, self.affection_before + gain)
        self.affection_change = self.affection_after - self.affection_before
        self.phase = "result"

    def confirm_result(self):
        """'시험 종료'를 누르면 그때 호감도를 저장하고 다음 주차로 넘어간다."""
        self.state.apply_affection(
            EXAM_EVENT,
            self.affection_change,
            score=self.exam_score,
            correct=self.correct_count,
            hints=len(self.hints_used),
        )
        self.on_exit()
        return "complete"

    # ──────────────────────────────────────────────
    # 8. main.py 연동 메서드
    # ──────────────────────────────────────────────
    def update(self, elapsed_ms):
        if self.phase == "story":
            self.dialogue_elapsed += elapsed_ms
        elif self.phase == "exam":
            elapsed = pygame.time.get_ticks() - self.start_time
            self.remaining_ms = max(0, TIME_LIMIT - elapsed)
            if self.remaining_ms <= 0:
                self.finish_exam(auto=True)

    def handle_event(self, event):
        clicked = event.type == pygame.MOUSEBUTTONDOWN and event.button == 1
        b = self.buttons

        if self.phase == "story":
            if event.type == pygame.KEYDOWN and event.key in (pygame.K_RETURN, pygame.K_SPACE, pygame.K_RIGHT):
                self.advance_story()
            elif clicked and b["next"].collidepoint(event.pos):
                self.advance_story()

        elif self.phase == "exam":
            if self.confirm_submit:
                if event.type == pygame.KEYDOWN and event.key in (pygame.K_RETURN, pygame.K_KP_ENTER):
                    self.finish_exam()
                elif clicked and b["yes"].collidepoint(event.pos):
                    self.finish_exam()
                elif clicked and b["no"].collidepoint(event.pos):
                    self.confirm_submit = False
                return None

            if clicked:
                if b["prev_q"].collidepoint(event.pos):
                    self.change_question(self.current_question - 1)
                    return None
                if b["next_q"].collidepoint(event.pos):
                    self.change_question(self.current_question + 1)
                    return None
                if b["hint"].collidepoint(event.pos):
                    self.show_hint = not self.show_hint
                    if self.show_hint:
                        self.hints_used.add(self.current_question)
                    return None
                if b["reset_code"].collidepoint(event.pos):
                    self.editor.set_content(QUESTION_BANK[self.current_question]["bad_code"])
                    self.save_answer()
                    return None
                if b["submit"].collidepoint(event.pos):
                    self.save_answer()
                    self.confirm_submit = True
                    return None
                for i, rect in enumerate(self.number_rects):
                    if rect.collidepoint(event.pos):
                        self.change_question(i)
                        return None

            self.editor.handle_event(event)
            self.save_answer()

        elif self.phase == "result":
            if clicked and b["retry"].collidepoint(event.pos):
                self.start_exam()          # 스토리는 건너뛰고 시험만 다시
            elif clicked and b["exit"].collidepoint(event.pos):
                return self.confirm_result()
            elif event.type == pygame.KEYDOWN and event.key in (pygame.K_RETURN, pygame.K_SPACE):
                return self.confirm_result()
            elif event.type == pygame.KEYDOWN and event.key == pygame.K_r:
                self.start_exam()

        return None

    # ──────────────────────────────────────────────
    # 9. 화면 그리기
    # ──────────────────────────────────────────────
    def draw(self, screen):
        if self.phase == "story":
            self.draw_story(screen)
        elif self.phase == "exam":
            self.draw_exam(screen)
        else:
            self.draw_result(screen)

    def button(self, screen, key, title, primary=False):
        self.skin.draw_button(screen, self.buttons[key], title, self.base_fonts["small"],
                              pygame.mouse.get_pos(), primary)

    def draw_story(self, screen):
        """다른 스토리 주차(main.py)와 같은 모양의 대화 화면."""
        f = self.base_fonts
        screen.blit(self.story_images[self.scene_index], (0, 0))
        self.skin.draw_panel(screen, (28, 24, 135, 46), radius=10)
        blit_text(screen, f["medium"], "15주차", (95, 45), GOLD, center=True)

        pygame.draw.rect(screen, NAVY, (0, ART_H, W, H - ART_H))
        pygame.draw.line(screen, GOLD, (0, ART_H), (W, ART_H), 3)

        speaker, line = self.current_line()
        self.skin.draw_panel(screen, (44, 495, 1192, 144))
        tag = self.skin.nameplate(speaker, f["medium"])
        screen.blit(tag, (65, 495 - tag.get_height() // 2))

        count = min(len(line), self.dialogue_elapsed // TYPE_INTERVAL_MS)
        for idx, wrapped in enumerate(wrap_text(line[:count], f["body"], 1100)):
            draw_text_outlined(screen, f["body"], wrapped, (69, 530 + idx * 39))
        if count >= len(line):
            draw_next_arrow(screen, 1200, 610, pygame.time.get_ticks())

        blit_text(screen, f["small"], f"Enter / 다음 : 계속   ·   STORY {self.scene_index + 1} / {len(STORY)}", (54, 670), GRAY)
        last = self.scene_index == len(STORY) - 1 and self.dialogue_index == len(STORY[-1]) - 1
        self.skin.draw_button(screen, self.buttons["next"], "시험 시작 ▶" if last else "다음 ▶",
                              f["medium"], pygame.mouse.get_pos(), primary=True)

    def original_font(self, size):
        if size not in self.original_fonts:
            self.original_fonts[size] = pygame.font.SysFont("consolas", size)
        return self.original_fonts[size]

    def draw_original_code(self, screen, code):
        rect = pygame.Rect(45, 200, 875, 135)
        draw_box(screen, rect, BLACK, RED)
        old_clip = screen.get_clip()
        screen.set_clip(rect.inflate(-10, -10))
        lines = code.split("\n")
        line_height = min(25, 110 // max(1, len(lines)))
        font = self.original_font(max(12, line_height - 1))
        for i, line in enumerate(lines):
            y = rect.y + 10 + i * line_height
            blit_text(screen, font, line, (rect.x + 55, y), RED)
            blit_text(screen, self.fonts["tiny"], i + 1, (rect.x + 15, y), GRAY)
        screen.set_clip(old_clip)

    def draw_exam(self, screen):
        f = self.fonts
        q = QUESTION_BANK[self.current_question]

        screen.fill(NAVY)
        pygame.draw.rect(screen, PANEL, (0, 0, W, 100))
        blit_text(screen, f["title"], "파이썬 응용 기말고사", (40, 12), GOLD)
        blit_text(screen, f["small"], "15주차 · DEBUGGING CHALLENGE", (43, 65), GRAY)

        # 남은 시간을 상단 헤더 우측에 배치 (main.py의 호감도 HUD(y=96)와 겹치지 않음)
        total = math.ceil(self.remaining_ms / 1000)
        timer_color = RED if self.remaining_ms <= 30000 else GOLD
        blit_text(screen, f["large"], f"남은 시간 {total // 60:02}:{total % 60:02}", (1095, 48), timer_color, center=True)
        blit_text(screen, f["large"], f"문제 {self.current_question + 1} / {QUESTION_COUNT}", (45, 110))

        pygame.draw.rect(screen, BUTTON, (45, 153, 1190, 7), border_radius=3)
        bar_width = int(1190 * self.remaining_ms / TIME_LIMIT)
        if bar_width > 0:
            pygame.draw.rect(screen, timer_color, (45, 153, bar_width, 7), border_radius=3)

        blit_text(screen, f["medium"], f"Q{self.current_question + 1}. {q['title']}", (45, 170), GOLD)
        blit_text(screen, f["small"], f"난이도: {LEVEL_NAMES[q['level']]}", (745, 175), GRAY)

        self.draw_original_code(screen, q["bad_code"])
        self.editor.draw(screen)

        blit_text(screen, f["small"], q["description"], (45, 577))
        if self.show_hint:
            draw_box(screen, pygame.Rect(45, 605, 875, 34), PANEL)
            blit_text(screen, f["small"], "힌트: " + q["hint"], (57, 610), GOLD)
        else:
            blit_text(screen, f["small"], "위 입력창에서 오류 코드를 직접 수정하세요.", (45, 607), BLUE)

        # 오른쪽 답안 현황
        draw_box(screen, pygame.Rect(955, 170, 280, 465))
        blit_text(screen, f["medium"], "답안 현황", (1095, 197), GOLD, center=True)
        for i, rect in enumerate(self.number_rects):
            if i == self.current_question:
                color, text_color = GOLD, NAVY
            elif not is_unchanged(self.answers[i], QUESTION_BANK[i]):
                color, text_color = GREEN, NAVY
            else:
                color, text_color = BUTTON, CREAM
            draw_box(screen, rect, color)
            blit_text(screen, f["medium"], i + 1, rect.center, text_color, center=True)

        edited = self.edited_count()
        blit_text(screen, f["medium"], f"수정 완료: {edited} / {QUESTION_COUNT}", (1095, 440), CREAM, center=True)
        blit_text(screen, f["small"], f"미수정: {QUESTION_COUNT - edited}문제", (1095, 475), GRAY, center=True)
        blit_text(screen, f["small"], f"힌트 사용: {len(self.hints_used)} / {QUESTION_COUNT}", (1095, 505), GRAY, center=True)
        pygame.draw.line(screen, GRAY, (975, 530), (1215, 530), 1)
        blit_text(screen, f["small"], "시험 안내", (1095, 550), GOLD, center=True)
        blit_text(screen, f["small"], "문제당 20점 / 총 100점", (1095, 580), CREAM, center=True)
        blit_text(screen, f["tiny"], "시간 종료 시 자동 제출", (1095, 608), GRAY, center=True)

        self.button(screen, "prev_q", "◀ 이전 문제")
        self.button(screen, "next_q", "다음 문제 ▶")
        self.button(screen, "hint", "힌트 닫기" if self.show_hint else "힌트 보기")
        self.button(screen, "reset_code", "코드 초기화")
        self.button(screen, "submit", "시험 제출", primary=True)

        if self.confirm_submit:
            self.draw_confirm(screen)

    def draw_confirm(self, screen):
        f = self.fonts
        overlay = pygame.Surface((W, H), pygame.SRCALPHA)
        overlay.fill((0, 0, 0, 175))
        screen.blit(overlay, (0, 0))
        self.skin.draw_panel(screen, pygame.Rect(350, 220, 580, 280))
        blit_text(screen, f["large"], "시험을 제출하시겠습니까?", (640, 265), GOLD, center=True)
        blit_text(screen, f["medium"], f"아직 수정하지 않은 문제: {QUESTION_COUNT - self.edited_count()}개", (640, 320), CREAM, center=True)
        blit_text(screen, f["small"], "제출 후에는 답안을 수정할 수 없습니다. (Enter: 제출)", (640, 355), GRAY, center=True)
        self.button(screen, "yes", "제출하기", primary=True)
        self.button(screen, "no", "돌아가기")

    def draw_result(self, screen):
        f = self.fonts
        _, image_key, _, my_line, professor_line = self.result

        screen.fill(NAVY)
        screen.blit(self.result_images[image_key], (0, 0))
        self.skin.draw_panel(screen, (28, 24, 260, 46), radius=10)
        blit_text(screen, self.base_fonts["medium"], "15주차 · 시험 결과", (158, 45), GOLD, center=True)

        # 점수판 (main.py의 호감도 HUD(y=96) 바로 아래에 배치)
        self.skin.draw_panel(screen, pygame.Rect(900, 180, 355, 165))
        blit_text(screen, f["score"], f"{self.exam_score} / 100", (1077, 225), GOLD, center=True)
        blit_text(screen, f["medium"], f"정답 {self.correct_count}개", (1077, 270), GREEN, center=True)
        blit_text(screen, f["small"], f"오답 {self.wrong_count}개   ·   미응답 {self.unanswered_count}개", (1077, 305), GRAY, center=True)

        pygame.draw.rect(screen, NAVY, (0, ART_H, W, H - ART_H))
        pygame.draw.line(screen, GOLD, (0, ART_H), (W, ART_H), 3)
        self.skin.draw_panel(screen, (44, 485, 1192, 150))
        blit_text(screen, f["medium"], "나", (70, 498), GOLD)
        blit_text(screen, f["medium"], my_line, (200, 498))
        blit_text(screen, f["medium"], "최웅 교수님", (70, 543), GOLD)
        blit_text(screen, f["medium"], professor_line, (200, 543))

        if self.already_recorded():
            change_text, change_color = "이미 반영된 시험이라 호감도는 그대로예요", GRAY
        else:
            change_color = GREEN if self.affection_change > 0 else RED if self.affection_change < 0 else GRAY
            change_text = (f"교수님 호감도 {self.affection_change:+d}점   "
                           f"({self.affection_before} → {self.affection_after})  · 시험 종료 시 반영")
        blit_text(screen, f["small"], change_text, (70, 595), change_color)

        submit_type = "시간 초과 자동 제출" if self.auto_submitted else "시험 제출 완료"
        blit_text(screen, f["small"], f"소요 시간: {self.used_seconds}초", (45, 655), GRAY)
        blit_text(screen, f["small"], submit_type, (45, 683), GRAY)

        self.button(screen, "retry", "다시 도전 (R)")
        self.button(screen, "exit", "시험 종료 ▶", primary=True)


# ──────────────────────────────────────────────
# 10. 단독 실행 테스트용 진입점
# ──────────────────────────────────────────────
if __name__ == "__main__":
    class TestState:
        """main.py의 ScoreState를 흉내 낸 테스트용 상태 (저장은 하지 않음)."""
        def __init__(self):
            self.professor_affection = 50
            self.completed_events = {}

        def apply_affection(self, event, change, choice=None, **extra):
            if event in self.completed_events:
                return 0
            self.professor_affection = max(0, min(100, self.professor_affection + change))
            self.completed_events[event] = {"change": change, **extra}
            return change

    pygame.init()
    pygame.display.set_caption("15주차 단독 테스트 - 운명의 기말고사")
    screen = pygame.display.set_mode((W, H), pygame.SCALED)
    clock = pygame.time.Clock()

    path = find_font_path()
    fonts = {
        "small": pygame.font.Font(path, 21),
        "medium": pygame.font.Font(path, 25),
        "body": pygame.font.Font(path, 31),
        "large": pygame.font.Font(path, 40),
        "hud": pygame.font.Font(path, 15),
    }
    state = TestState()
    game = Week15(state, fonts)
    skin = UISkin()

    running = True
    while running:
        elapsed_ms = clock.tick(60)
        for event in pygame.event.get():
            if event.type == pygame.QUIT or (event.type == pygame.KEYDOWN and event.key == pygame.K_ESCAPE):
                running = False
            elif game.handle_event(event) == "complete":
                print(f"[15주차 종료] 점수={game.exam_score}, 호감도={state.professor_affection}")
                running = False
        game.update(elapsed_ms)
        game.draw(screen)
        skin.draw_affection_hud(screen, state.professor_affection, fonts, None, (1252, 96))
        pygame.display.flip()

    game.on_exit()
    pygame.quit()  # ai활용 끝