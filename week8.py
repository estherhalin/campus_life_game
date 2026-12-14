import json
import os
import unicodedata
from pathlib import Path
import pygame
from ui_skin import UISkin, draw_text_outlined, draw_next_arrow

MODE = "game"
TITLE = "중간고사"

SCREEN_W, SCREEN_H, ART_H = 1280, 720, 470
INTERNAL_W, INTERNAL_H = 640, 360
FPS = 60
TYPE_INTERVAL_MS = 40

BASE_DIR = Path(__file__).resolve().parent
SEARCH_DIRS = [
    BASE_DIR / "assets",
    BASE_DIR / "assets" / "8주차",
    BASE_DIR,
]
SCORE_FILE = BASE_DIR / "midterm_score.json"
CUSTOM_FONT_NAME = "6주차_글씨체.ttf"
MIDTERM_EVENT = "week8_midterm"

DARK = (23, 29, 49)
GOLD = (241, 209, 157)
CREAM = (251, 248, 241)
MUTED = (174, 184, 204)
#ai 활용시작
C_PAPER = (255, 255, 255)
C_LINE = (226, 232, 242)
C_MARGIN = (214, 120, 120)
C_INK = (40, 36, 52)
C_PANEL = (246, 248, 251)
C_CODE_BG = (44, 42, 64)
C_CODE_TX = (190, 240, 190)
C_BTN = (255, 255, 255)
C_BTN_HOVER = (255, 238, 170)
C_BTN_SEL = (150, 205, 255)
C_SHADOW = (160, 162, 175)
C_SUBMIT = (255, 120, 110)
C_SUBMIT_HOVER = (255, 160, 140)
C_DISABLED = (200, 195, 180)
#ai 활용 끝

QUESTIONS = [
    {
        "question": "다음 중 파이썬 Tkinter에서 윈도우 창의 크기를 지정하는 코드로 옳은 것은?(5점)",
        "choices": [
            'window.title("300x200")',
            'window.geometry("300x200")',
            "window.size(300, 200)",
            'window.config("300x200")',
            "window.resize(300, 200)",
        ],
        "answer": 1,
        "points": 5,
    },
    {
        "question": "다음 중 정보를 표시하는 메세지 박스를 고르시오.(5점)",
        "choices": [
            "showinfo()",
            "showwarning()",
            "showerror()",
            "askyesno()",
            "askokcancel()",
        ],
        "answer": 0,
        "points": 5,
    }, #ai 활용 시작
    {
        "question": "다음 파이썬 코드의 실행 결과로 옳은 것은?(5점)",
        "code": "total = 0\n\nfor i in range(2, 10, 2):\n    total += i\n\nprint(total)",
        "choices": ["10", "12", "18", "20", "30"],
        "answer": 3,
        "points": 5,
    }, #ai활용 끝
    { 
        "question": "다음 파이썬 코드의 실행 결과로 옳은 것은?(5점)",
        "code": (
            'num = 15\n\nif num % 2 == 0:\n    print("짝수")\n'
            'elif num % 3 == 0:\n    print("3의 배수")\nelse:\n    print("기타")'
        ),
        "choices": ["짝수", "3의 배수", "기타", "아무것도 출력되지 않는다", "오류가 남"],
        "answer": 1,
        "points": 5,
    },
    {
        "question": "다음 파이썬 코드의 실행 결과로 옳은 것은?(5점)",
        "code": (
            'fruits = ["apple", "banana", "strawberry"]\n\n'
            'fruits[1] = "orange"\nfruits.append("grape")\n\n'
            "print(fruits[1], fruits[3])"
        ),
        "choices": [
            "apple banana",
            "banana grape",
            "orange cherry",
            "orange grape",
            "cherry grape",
        ],
        "answer": 3,
        "points": 5,
    },
]
MARKERS = ["①", "②", "③", "④", "⑤"]

IMG_MORNING = "8주차_아침.png"
IMG_RESOLVE = "8주차_필기.png"
IMG_EXAM_ROOM = "8주차_시험시작전.png"
IMG_FINISHED = "8주차_시험끝.png"
IMG_FINISHED_2 = "8주차_시험끝2.png"

INTRO_DIALOGUES = [
    ("나", "(알람 소리에 눈을 번쩍 떴다.)", IMG_MORNING),
    ("나", "오늘... 중간고사 날이잖아!", IMG_MORNING),
    ("나", "그래도 8주 동안 열심히 해왔으니까 괜찮을 거야.", IMG_RESOLVE),
    ("나", "필기도 다시 봤고, 문제도 꽤 풀어봤고...", IMG_RESOLVE),
    ("나", "후....긴장하지 말자", IMG_RESOLVE),
    ("나", "(시험장에 들어서자 시험지가 나눠졌다.)", IMG_EXAM_ROOM),
    ("나", "...시작이다. 집중하자!!", IMG_EXAM_ROOM),
]

ENDING_DIALOGUES = [
    ("나", "끝났다 !! 드디어 중간고사 끝!!!", IMG_FINISHED),
    ("나", "헷갈리는 문제도 몇 개 있었지만...", IMG_FINISHED_2),
    ("나", "노력한 만큼 좋은 결과가 나왔으면 좋겠어", IMG_FINISHED_2),
]
#ai 활용 시작
def nfc(text):
    return unicodedata.normalize("NFC", text)

def find_asset_file(filename):
    """assets 및 현재 폴더에서 한글 자소/확장자 차이를 무시하고 파일을 찾는다."""
    if not filename:
        return ""
    wanted_nfc = nfc(filename)
    wanted_stem = nfc(Path(filename).stem).lower()
    valid_exts = (".png", ".jpg", ".jpeg", ".webp", ".bmp", ".ttf", ".otf")

    for folder in SEARCH_DIRS:
        if not folder.is_dir():
            continue
        for f in os.listdir(folder):
            if nfc(f) == wanted_nfc:
                return str(folder / f)

    for folder in SEARCH_DIRS:
        if not folder.is_dir():
            continue
        for f in os.listdir(folder):
            p = Path(f)
            if nfc(p.stem).lower() == wanted_stem and p.suffix.lower() in valid_exts:
                return str(folder / f)
    return ""

class FontManager:
    CANDIDATES = [
        "malgungothic", "malgun gothic",
        "applesdgothicneo", "applegothic",
        "nanumgothic", "nanumbarungothic", "nanumgothiccoding",
        "notosanscjkkr", "notosanskr", "notosanscjk",
        "gulim", "dotum", "batang", "d2coding",
    ]

    def __init__(self, custom_name=None):
        self.path = self._find_font(custom_name)
        self._cache = {}

    def _find_font(self, custom_name):
        if custom_name:
            found = find_asset_file(custom_name)
            if found:
                return found
        for name in self.CANDIDATES:
            try:
                path = pygame.font.match_font(name)
            except Exception:
                path = None
            if path:
                return path
        return None

    def get(self, size):
        if size not in self._cache:
            try:
                font = pygame.font.Font(self.path, size) if self.path else pygame.font.Font(None, size + 6)
            except Exception:
                font = pygame.font.Font(None, size + 6)
            self._cache[size] = font
        return self._cache[size]

def draw_pixel_text(surf, font, text, pos, color=C_INK):
    if text:
        surf.blit(font.render(text, False, color), pos)

def draw_text(surf, font, text, xy, color=CREAM, center=False):
    rendered = font.render(str(text), True, color)
    rect = rendered.get_rect(center=xy) if center else rendered.get_rect(topleft=xy)
    surf.blit(rendered, rect)

def wrap_text(text, font, max_w):
    lines = []
    for raw in text.split("\n"):
        if font.size(raw)[0] <= max_w:
            lines.append(raw)
            continue
        cur = ""
        for ch in raw:
            if cur and font.size(cur + ch)[0] > max_w:
                lines.append(cur)
                cur = ch
            else:
                cur += ch
        lines.append(cur)
    return lines

def draw_paper(surf):
    surf.fill(C_PAPER)
    for y in range(40, INTERNAL_H, 12):
        pygame.draw.line(surf, C_LINE, (0, y), (INTERNAL_W, y))
    pygame.draw.line(surf, C_MARGIN, (14, 0), (14, INTERNAL_H), 2)
    pygame.draw.rect(surf, C_INK, surf.get_rect(), 4)

def draw_pixel_button(surf, rect, text, font, fill, text_color=C_INK, center=False):
    pygame.draw.rect(surf, C_SHADOW, rect.move(2, 2))
    pygame.draw.rect(surf, fill, rect)
    pygame.draw.rect(surf, C_INK, rect, 2)
    tw, th = font.size(text)
    x = rect.centerx - tw // 2 if center else rect.x + 8
    draw_pixel_text(surf, font, text, (x, rect.centery - th // 2), text_color)

def save_score(score, max_score, path=SCORE_FILE):
    try:
        with open(path, "w", encoding="utf-8") as f:
            json.dump({"midterm_score": score, "max_score": max_score}, f, ensure_ascii=False, indent=2)
    except OSError:
        pass

def load_score(path=SCORE_FILE):
    try:
        with open(path, encoding="utf-8") as f:
            return json.load(f)["midterm_score"]
    except (OSError, KeyError, ValueError):
        return None
#ai활용 끝
class TitleScene:
    START_RECT = pygame.Rect(INTERNAL_W // 2 - 80, 230, 160, 36)

    def __init__(self, fonts, title="파이썬 중간고사", subtitle="객관식 5문제 / 25점 만점"):
        self.fonts = fonts
        self.title = title
        self.subtitle = subtitle
        self.finished = False
        self.mouse_pos = (0, 0)
#ai 활용 시작
    def handle_event(self, event, mouse_pos):
        if event.type == pygame.MOUSEBUTTONDOWN and event.button == 1:
            if self.START_RECT.collidepoint(mouse_pos):
                self.finished = True
        elif event.type == pygame.KEYDOWN and event.key in (pygame.K_RETURN, pygame.K_SPACE):
            self.finished = True

    def update(self, mouse_pos):
        self.mouse_pos = mouse_pos

    def draw(self, surf):
        draw_paper(surf)
        box = pygame.Rect(90, 70, INTERNAL_W - 180, 110)
        pygame.draw.rect(surf, C_SHADOW, box.move(4, 4))
        pygame.draw.rect(surf, C_PANEL, box)
        pygame.draw.rect(surf, C_INK, box, 3)

        f_title = self.fonts.get(40)
        tw, _ = f_title.size(self.title)
        draw_pixel_text(surf, f_title, self.title, (box.centerx - tw // 2, box.y + 22))

        f_sub = self.fonts.get(14)
        sw = f_sub.size(self.subtitle)[0]
        draw_pixel_text(surf, f_sub, self.subtitle, (box.centerx - sw // 2, box.bottom - 30))

        hover = self.START_RECT.collidepoint(self.mouse_pos)
        draw_pixel_button(
            surf, self.START_RECT, "시험 보기", self.fonts.get(18),
            C_BTN_HOVER if hover else C_BTN, center=True,
        )

class ExamScene:
    PANEL_RECT = pygame.Rect(20, 34, 600, 136)
    CHOICE_RECTS = [pygame.Rect(30, 178 + i * 28, 580, 24) for i in range(5)]
    PREV_RECT = pygame.Rect(30, 328, 90, 24)
    NEXT_RECT = pygame.Rect(520, 328, 90, 24)
    SUBMIT_RECT = pygame.Rect(240, 326, 160, 28)

    def __init__(self, fonts, questions, title="파이썬 중간고사"):
        self.fonts = fonts
        self.questions = questions
        self.title = title
        self.index = 0
        self.answers = [None] * len(questions)
        self.finished = False
        self.score = 0
        self.max_score = sum(q.get("points", 5) for q in questions)
        self.mouse_pos = (0, 0)

    @property
    def all_answered(self):
        return all(a is not None for a in self.answers)

    def _submit(self):
        self.score = sum(
            q.get("points", 5)
            for q, a in zip(self.questions, self.answers)
            if a == q["answer"]
        )
        self.finished = True

    def handle_event(self, event, mouse_pos):
        if event.type == pygame.MOUSEBUTTONDOWN and event.button == 1:
            for i, rect in enumerate(self.CHOICE_RECTS):
                if rect.collidepoint(mouse_pos):
                    self.answers[self.index] = i
                    return
            if self.PREV_RECT.collidepoint(mouse_pos) and self.index > 0:
                self.index -= 1
            elif self.NEXT_RECT.collidepoint(mouse_pos) and self.index < len(self.questions) - 1:
                self.index += 1
            elif self.all_answered and self.SUBMIT_RECT.collidepoint(mouse_pos):
                self._submit()

        elif event.type == pygame.KEYDOWN:
            if pygame.K_1 <= event.key <= pygame.K_5:
                self.answers[self.index] = event.key - pygame.K_1
            elif event.key == pygame.K_LEFT and self.index > 0:
                self.index -= 1
            elif event.key == pygame.K_RIGHT and self.index < len(self.questions) - 1:
                self.index += 1
            elif event.key == pygame.K_RETURN and self.all_answered:
                self._submit()

    def update(self, mouse_pos):
        self.mouse_pos = mouse_pos

    def draw(self, surf):
        draw_paper(surf)
        self._draw_header(surf)
        self._draw_question(surf)
        self._draw_choices(surf)
        self._draw_nav(surf)

    def _draw_header(self, surf):
        f = self.fonts.get(14)
        draw_pixel_text(surf, f, f"{self.title}  ({self.max_score}점 만점)", (22, 8))
        for i, a in enumerate(self.answers):
            r = pygame.Rect(INTERNAL_W - 24 - (len(self.answers) - i) * 16, 9, 12, 12)
            if a is not None:
                pygame.draw.rect(surf, C_INK, r)
            pygame.draw.rect(surf, C_INK, r, 2)
            if i == self.index:
                pygame.draw.rect(surf, C_SUBMIT, r.inflate(6, 6), 2)

    def _draw_question(self, surf):
        q = self.questions[self.index]
        panel = self.PANEL_RECT
        pygame.draw.rect(surf, C_SHADOW, panel.move(3, 3))
        pygame.draw.rect(surf, C_PANEL, panel)
        pygame.draw.rect(surf, C_INK, panel, 2)

        f_q = self.fonts.get(14)
        y = panel.y + 8
        text = f"{self.index + 1}. {q['question']}"
        for line in wrap_text(text, f_q, panel.w - 20):
            draw_pixel_text(surf, f_q, line, (panel.x + 10, y))
            y += 18

        code = q.get("code")
        if code:
            f_c = self.fonts.get(12)
            lines = code.split("\n")
            lh = 14
            box = pygame.Rect(panel.x + 10, y + 2, panel.w - 20, len(lines) * lh + 8)
            pygame.draw.rect(surf, C_CODE_BG, box)
            pygame.draw.rect(surf, C_INK, box, 2)
            cy = box.y + 4
            for line in lines:
                draw_pixel_text(surf, f_c, line, (box.x + 8, cy), C_CODE_TX)
                cy += lh

    def _draw_choices(self, surf):
        q = self.questions[self.index]
        f = self.fonts.get(13)
        for i, rect in enumerate(self.CHOICE_RECTS):
            if self.answers[self.index] == i:
                fill = C_BTN_SEL
            elif rect.collidepoint(self.mouse_pos):
                fill = C_BTN_HOVER
            else:
                fill = C_BTN
            draw_pixel_button(surf, rect, f"{MARKERS[i]} {q['choices'][i]}", f, fill)

    def _draw_nav(self, surf):
        f = self.fonts.get(13)
        last = len(self.questions) - 1
        for rect, label, enabled in (
            (self.PREV_RECT, "◀ 이전", self.index > 0),
            (self.NEXT_RECT, "다음 ▶", self.index < last),
        ):
            if not enabled:
                fill, tc = C_DISABLED, (150, 145, 130)
            elif rect.collidepoint(self.mouse_pos):
                fill, tc = C_BTN_HOVER, C_INK
            else:
                fill, tc = C_BTN, C_INK
            draw_pixel_button(surf, rect, label, f, fill, tc, center=True)

        if self.all_answered:
            hover = self.SUBMIT_RECT.collidepoint(self.mouse_pos)
            draw_pixel_button(
                surf, self.SUBMIT_RECT, "제출하기", self.fonts.get(14),
                C_SUBMIT_HOVER if hover else C_SUBMIT, (255, 255, 255), center=True,
            )
        else:
            left = self.answers.count(None)
            msg = f"남은 문제 {left}개"
            w = f.size(msg)[0]
            draw_pixel_text(surf, f, msg, (INTERNAL_W // 2 - w // 2, 332))

class Week8:
    def __init__(self, state=None, fonts=None, load_image=None):
        self.state = state
        self.fonts = fonts or self._default_fonts()
        self.skin = UISkin()

        self.exam_fonts = FontManager(CUSTOM_FONT_NAME)
        self.canvas = pygame.Surface((INTERNAL_W, INTERNAL_H))
        self._story_img_cache = {}

        self.buttons = {
            "previous": pygame.Rect(899, 653, 150, 51),
            "next": pygame.Rect(1060, 653, 174, 51),
        }

        self.phase = "intro_story"
        self.dialogues = INTRO_DIALOGUES
        self.dialogue_index = 0
        self.visible_chars = 0
        self.type_elapsed_ms = 0

        self.exam_scene = None
        self.exam_score = 0
        self.max_score = sum(q.get("points", 5) for q in QUESTIONS)

    def _default_fonts(self):
        fm = FontManager(None)
        return {
            "small": fm.get(21),
            "medium": fm.get(25),
            "body": fm.get(31),
            "large": fm.get(40),
            "hud": fm.get(15),
        }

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

    def _to_internal(self, pos):
        return int(pos[0] * INTERNAL_W / SCREEN_W), int(pos[1] * INTERNAL_H / SCREEN_H)

    def _restart_typing(self):
        self.visible_chars = 0
        self.type_elapsed_ms = 0

    def _story_next(self):
        text = self.dialogues[self.dialogue_index][1]
        if self.visible_chars < len(text):
            self.visible_chars = len(text)
            self.type_elapsed_ms = 0
            return None

        if self.dialogue_index + 1 < len(self.dialogues):
            self.dialogue_index += 1
            self._restart_typing()
            return None

        if self.phase == "intro_story":
            self.exam_scene = TitleScene(self.exam_fonts)
            self.phase = "exam_title"
            return None

        if self.phase == "ending_story":
            return "complete"
        return None

    def _story_prev(self):
        if self.dialogue_index > 0:
            self.dialogue_index -= 1
            self._restart_typing()

    def handle_event(self, event):
        if self.phase in ("intro_story", "ending_story"):
            if event.type == pygame.KEYDOWN:
                if event.key in (pygame.K_RETURN, pygame.K_SPACE, pygame.K_RIGHT):
                    return self._story_next()
                elif event.key == pygame.K_LEFT:
                    self._story_prev()
            elif event.type == pygame.MOUSEBUTTONDOWN and event.button == 1:
                if self.buttons["next"].collidepoint(event.pos):
                    return self._story_next()
                elif self.buttons["previous"].collidepoint(event.pos):
                    self._story_prev()
            return None

        if self.phase in ("exam_title", "exam_play") and self.exam_scene:
            pos = self._to_internal(event.pos) if hasattr(event, "pos") else self._to_internal(pygame.mouse.get_pos())
            self.exam_scene.handle_event(event, pos)
            self._check_exam_transition()
        return None

    def _check_exam_transition(self):
        if not self.exam_scene or not self.exam_scene.finished:
            return
        if self.phase == "exam_title":
            self.exam_scene = ExamScene(self.exam_fonts, QUESTIONS)
            self.phase = "exam_play"
        elif self.phase == "exam_play":
            self.exam_score = self.exam_scene.score
            self.max_score = self.exam_scene.max_score
            save_score(self.exam_score, self.max_score)
            if self.state is not None:
                self.state.apply_affection(
                    MIDTERM_EVENT,
                    self.exam_score,
                    score=self.exam_score,
                    max_score=self.max_score,
                )
            self.dialogues = ENDING_DIALOGUES
            self.dialogue_index = 0
            self._restart_typing()
            self.phase = "ending_story"


    def update(self, elapsed_ms):
        if self.phase in ("intro_story", "ending_story"):
            total = len(self.dialogues[self.dialogue_index][1])
            if self.visible_chars < total:
                self.type_elapsed_ms += elapsed_ms
                added = self.type_elapsed_ms // TYPE_INTERVAL_MS
                if added:
                    self.visible_chars = min(total, self.visible_chars + added)
                    self.type_elapsed_ms %= TYPE_INTERVAL_MS
            return

        if self.phase in ("exam_title", "exam_play") and self.exam_scene:
            self.exam_scene.update(self._to_internal(pygame.mouse.get_pos()))
            self._check_exam_transition()


    def draw(self, screen):
        if self.phase in ("intro_story", "ending_story"):
            self._draw_story(screen, pygame.mouse.get_pos())
        elif self.phase in ("exam_title", "exam_play") and self.exam_scene:
            self.exam_scene.draw(self.canvas)
            pygame.transform.scale(self.canvas, screen.get_size(), screen)

    def _draw_story(self, screen, mouse):
        speaker, line, img_name = self.dialogues[self.dialogue_index]
        img = self._get_story_image(img_name)
        if img:
            screen.blit(img, (0, 0))
        else:
            pygame.draw.rect(screen, (38, 44, 68), (0, 0, SCREEN_W, ART_H))
            draw_text_outlined(screen, self.fonts["large"], "8주차 · 중간고사", (SCREEN_W // 2, ART_H // 2 - 15), GOLD, center=True)
            draw_text(screen, self.fonts["small"], f"(assets/{img_name} 이미지를 넣으면 표시됩니다)", (SCREEN_W // 2, ART_H // 2 + 35), MUTED, center=True)

        self.skin.draw_panel(screen, (28, 24, 135, 46), radius=12)
        draw_text(screen, self.fonts["medium"], "8주차", (95, 45), GOLD, center=True)

        pygame.draw.rect(screen, DARK, (0, ART_H, SCREEN_W, SCREEN_H - ART_H))
        pygame.draw.line(screen, GOLD, (0, ART_H), (SCREEN_W, ART_H), 3)

        self.skin.draw_panel(screen, (44, 495, 1192, 144))
        tag = self.skin.nameplate(speaker, self.fonts["medium"])
        screen.blit(tag, (65, 495 - tag.get_height() // 2))
        draw_text(screen, self.fonts["small"], f"대사 {self.dialogue_index + 1}/{len(self.dialogues)}", (1100, 518), MUTED)

        for idx, wrapped in enumerate(wrap_text(line[:self.visible_chars], self.fonts["body"], 1100)):
            draw_text_outlined(screen, self.fonts["body"], wrapped, (69, 530 + idx * 39))

        if self.visible_chars >= len(line):
            draw_next_arrow(screen, 1200, 610, pygame.time.get_ticks())

        draw_text(screen, self.fonts["small"], "Enter / 다음 : 문장 완성 → 다음 대사", (54, 670), MUTED)
        self.skin.draw_button(screen, self.buttons["previous"], "◀ 이전", self.fonts["medium"], mouse)
        self.skin.draw_button(screen, self.buttons["next"], "다음 ▶", self.fonts["medium"], mouse, primary=True)


if __name__ == "__main__":
    pygame.init()
    screen = pygame.display.set_mode((SCREEN_W, SCREEN_H), pygame.SCALED)
    pygame.display.set_caption("8주차 단독 테스트 - 중간고사")
    clock = pygame.time.Clock()

    game = Week8()
    running = True
    while running:
        elapsed_ms = clock.tick(FPS)
        for event in pygame.event.get():
            if event.type == pygame.QUIT or (event.type == pygame.KEYDOWN and event.key == pygame.K_ESCAPE):
                running = False
            elif game.handle_event(event) == "complete":
                print(f"[8주차 완료] 중간고사 점수: {game.exam_score} / {game.max_score}")
                running = False
        game.update(elapsed_ms)
        game.draw(screen)
        pygame.display.flip()

    pygame.quit()
#ai활용 끝