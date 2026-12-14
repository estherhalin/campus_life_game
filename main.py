from pathlib import Path
import os
import importlib
import json
import pygame
from ui_skin import UISkin, draw_text_outlined, draw_next_arrow, load_affection_faces

# ──────────────────────────────────────────────
# 1. 기본 설정값
# ──────────────────────────────────────────────
ROOT = Path(__file__).resolve().parent
ASSETS = ROOT / "assets"
SAVE_FILE = ROOT / "save.json"
W, H, ART_H = 1280, 720, 470
FPS = 60
TYPE_INTERVAL_MS = 45

DARK = (23, 29, 49)
GOLD = (241, 209, 157)
CREAM = (251, 248, 241)
MUTED = (174, 184, 204)

# 진행할 전체 주차 목록 (순서대로 week{N}.py 파일의 Week{N} 클래스를 실행)
WEEK_LIST = [0, 1, 2, 4, 6, 8, 9, 11, 15, 16]
MAX_WEEK = WEEK_LIST[-1] + 1


# ──────────────────────────────────────────────
# 2. 도우미 함수
# ──────────────────────────────────────────────
def find_korean_font():
    for name in ("malgungothic", "malgun gothic", "nanumgothic", "notosanscjkkr", "applegothic"):
        font = pygame.font.match_font(name)
        if font:
            return font
    if os.name == "nt":
        path = Path(os.environ.get("WINDIR", "C:/Windows")) / "Fonts" / "malgun.ttf"
        if path.exists():
            return str(path)
    return None


def draw_panel(surface, rect, color, outline=None, radius=14, line_width=2):
    rect = pygame.Rect(rect)
    overlay = pygame.Surface(rect.size, pygame.SRCALPHA)
    pygame.draw.rect(overlay, color, overlay.get_rect(), border_radius=radius)
    if outline:
        pygame.draw.rect(overlay, outline, overlay.get_rect().inflate(-2, -2), line_width, border_radius=radius)
    surface.blit(overlay, rect.topleft)


def draw_text(surface, font, text, xy, color=CREAM, center=False):
    rendered = font.render(text, True, color)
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


# ──────────────────────────────────────────────
# 3. 게임 상태 및 저장 관리 (기존 ScoreState 유지)
# ──────────────────────────────────────────────
class ScoreState:
    def __init__(self, game):
        self.game = game

    @property
    def completed_events(self):
        return self.game.events

    @property
    def professor_affection(self):
        return self.game.professor_affection

    def apply_affection(self, event, change, choice=None, **extra):
        if event in self.completed_events:
            return 0
        before = self.game.professor_affection
        self.game.professor_affection = min(100, before + change)
        change = self.game.professor_affection - before
        item = {"change": change}
        if choice is not None:
            item["choice"] = choice
        item.update(extra)
        self.completed_events[event] = item
        self.game.save_progress()
        return change

    def advance(self, week, event):
        self.completed_events[event] = {"completed": True}
        self.game.set_progress(self.game.current_week + 1)


# ──────────────────────────────────────────────
# 4. 게임 본체 클래스
# ──────────────────────────────────────────────
class Game:
    def __init__(self):
        pygame.init()
        pygame.mixer.music.load(str(ASSETS / "woong_opening_bgm.mp3"))
        pygame.mixer.music.set_volume(0.35)
        pygame.mixer.music.play(-1)
        pygame.display.set_caption("웅교수님의 낙제생이 되었다")
        # SCALED: 창 크기가 바뀌어도 화면 비율 유지 / RESIZABLE: 창 크기 조절, 초록 버튼(전체화면) 허용
        self.screen = pygame.display.set_mode((W, H), pygame.SCALED | pygame.RESIZABLE)
        self.clock = pygame.time.Clock()

        font_path = find_korean_font()
        self.fonts = {
            "small": pygame.font.Font(font_path, 21),
            "medium": pygame.font.Font(font_path, 25),
            "body": pygame.font.Font(font_path, 31),
            "large": pygame.font.Font(font_path, 40),
            "hud": pygame.font.Font(font_path, 15),
        }
        self.skin = UISkin()
        self.affection_faces = load_affection_faces(ASSETS)
        self.hud_value = None

        self.title_art = self.load_image("title.jpg", (W, H))

        self.mode = "title"  # title | week_story | week_game | ending
        self.events = {}
        self.professor_affection = 40   # 시작 호감도
        self.next_week = self.load_progress()
        self.score_state = ScoreState(self)

        self.active_week = None
        self.active_title = ""
        self.current_week = 0
        self.replay_story = False
        self.notice = ""
        self.confirm_reset = False

        self.buttons = {
            "start": pygame.Rect(485, 618, 310, 70),
            "previous": pygame.Rect(899, 653, 150, 51),
            "next": pygame.Rect(1060, 653, 174, 51),
            "revisit": pygame.Rect(42, 641, 240, 54),
            "reset": pygame.Rect(42, 585, 160, 40),
            "reset_yes": pygame.Rect(400, 395, 220, 56),
            "reset_no": pygame.Rect(660, 395, 220, 56),
            "ending_back": pygame.Rect(490, 455, 300, 66),
        }

    # ── 저장 / 불러오기 ──
    def load_progress(self):
        try:
            data = json.loads(SAVE_FILE.read_text(encoding="utf-8"))
            week = int(data.get("next_week", 0))
            events = data.get("events", data.get("week2_events", {}))
            self.events = events if isinstance(events, dict) else {}
            affection = int(data.get("professor_affection", 40))
            self.professor_affection = min(100, affection)
            return week if 0 <= week <= MAX_WEEK else 0
        except (OSError, ValueError, TypeError, AttributeError):
            return 0

    def save_progress(self):
        try:
            data = {
                "next_week": self.next_week,
                "events": self.events,
                "professor_affection": self.professor_affection,
            }
            temp = SAVE_FILE.with_suffix(".tmp")
            temp.write_text(json.dumps(data, ensure_ascii=False), encoding="utf-8")
            temp.replace(SAVE_FILE)
        except OSError:
            pass

    def set_progress(self, week):
        self.next_week = max(self.next_week, week)
        self.save_progress()

    def reset_game(self):
        self.next_week = 0
        self.events = {}
        self.professor_affection = 40   # 시작 호감도
        self.hud_value = None
        self.current_week = 0
        self.active_week = None
        self.replay_story = False
        self.notice = ""
        self.save_progress()
        self.confirm_reset = False
        self.mode = "title"

    def load_image(self, name, size):
        path = ASSETS / name
        if not path.is_file():
            raise FileNotFoundError(f"이미지를 찾을 수 없습니다: {path}")
        return pygame.transform.smoothscale(pygame.image.load(str(path)).convert(), size)

    def button(self, key, title, mouse, primary=False):
        self.skin.draw_button(self.screen, self.buttons[key], title, self.fonts["medium"], mouse, primary)

    # ── 주차 탐색 및 로딩 ──
    def playable_week(self):
        return next((w for w in WEEK_LIST if w >= self.next_week), None)

    def start_next(self):
        week = self.playable_week()
        if week is None:
            self.mode = "ending"
            return
        self.start_week(week)

    def start_week(self, week):
        if week == 1:
            pygame.mixer.music.fadeout(800)
        """week{N}.py 파일에서 Week{N} 클래스를 동적으로 불러와 실행한다."""
        self.current_week = week
        module_name = f"week{week}"
        class_name = f"Week{week}"

        self.screen.fill((12, 16, 31))
        draw_text(self.screen, self.fonts["medium"], f"{week}주차 불러오는 중...", (W // 2, H // 2), GOLD, center=True)
        pygame.display.flip()

        try:
            module = importlib.import_module(module_name)
            week_class = getattr(module, class_name)
            week_mode = getattr(module, "MODE", "game")
            self.active_title = getattr(module, "TITLE", "")

            if week_mode == "story":
                self.active_week = week_class(self.score_state, self.load_image, (W, ART_H), TYPE_INTERVAL_MS)
                self.mode = "week_story"
            else:
                # 독립형 미니게임: 인자 형태에 따라 유연하게 생성
                try:
                    self.active_week = week_class(self.score_state, self.fonts, self.load_image)
                except TypeError:
                    try:
                        self.active_week = week_class(self.fonts)
                    except TypeError:
                        self.active_week = week_class()
                self.mode = "week_game"
        except Exception as error:
            print(f"[{week}주차 불러오기 실패]", repr(error))
            self.notice = f"{module_name}.py 불러오기 실패: {type(error).__name__} - {error}"
            self.mode = "title"

    def week_completed(self):
        """현재 주차가 'complete'를 반환했을 때 호출된다."""
        if self.replay_story:
            self.replay_story = False
            self.mode = "title"
            return

        score = getattr(self.active_week, "score", None)
        if isinstance(score, int):
            self.score_state.apply_affection(f"week{self.current_week}_score", score)

        self.set_progress(self.current_week + 1)
        self.start_next()

    def week_game_over(self):
        """11주차 폐강 엔딩에서 '여기서 마치기'를 골랐을 때: 남은 주차를 건너뛰고 엔딩으로."""
        self.set_progress(MAX_WEEK)
        self.mode = "ending"

    # ── 화면 그리기 ──
    def draw_title(self, mouse):
        self.screen.blit(self.title_art, (0, 0))
        if self.next_week >= 1 and self.playable_week() is None:
            label = "엔딩 보기  ▶"
        elif self.next_week >= 1:
            label = "이어하기  ▶"
        else:
            label = "게임 시작  ▶"
        self.button("start", label, mouse, primary=True)

        if self.next_week >= 1:
            self.button("revisit", "0주차 다시 보기", mouse)
            self.button("reset", "게임 초기화", mouse)
        if self.notice:
            draw_text(self.screen, self.fonts["small"], self.notice, (W // 2, 595), (250, 147, 146), center=True)
        self.draw_reset_confirm(mouse)

    def draw_reset_confirm(self, mouse):
        if not self.confirm_reset:
            return
        shade = pygame.Surface((W, H), pygame.SRCALPHA)
        shade.fill((12, 16, 31, 190))
        self.screen.blit(shade, (0, 0))
        draw_panel(self.screen, (380, 250, 520, 230), (32, 45, 75, 255), (244, 209, 156, 255), 20)
        draw_text(self.screen, self.fonts["body"], "정말 초기화하시겠습니까?", (640, 305), GOLD, center=True)
        draw_text(self.screen, self.fonts["small"], "진행 기록과 호감도가 모두 사라지고 처음부터 시작됩니다.", (640, 352), MUTED, center=True)
        self.button("reset_yes", "초기화", mouse, primary=True)
        self.button("reset_no", "취소", mouse)

    def draw_affection_hud(self, topright=(1252, 20)):
        target = self.professor_affection
        if self.hud_value is None or abs(target - self.hud_value) < 0.2:
            self.hud_value = float(target)
        else:
            self.hud_value += (target - self.hud_value) * 0.08
        self.skin.draw_affection_hud(self.screen, self.hud_value, self.fonts, self.affection_faces, topright)

    def draw_story_week(self, week, mouse):
        self.screen.blit(week.art[week.scene_index], (0, 0))
        self.skin.draw_panel(self.screen, (28, 24, 135, 46), radius=10)
        draw_text(self.screen, self.fonts["medium"], f"{self.current_week}주차", (95, 45), GOLD, center=True)

        # 0주차가 아닐 때만 우측 상단 호감도 HUD 표시
        if self.current_week > 0:
            self.draw_affection_hud()

        pygame.draw.rect(self.screen, DARK, (0, ART_H, W, H - ART_H))
        pygame.draw.line(self.screen, GOLD, (0, ART_H), (W, ART_H), 3)

        if week.phase == "dialogue":
            speaker, line = week.dialogue()[week.dialogue_index]
            self.skin.draw_panel(self.screen, (44, 495, 1192, 144))
            tag = self.skin.nameplate(speaker, self.fonts["medium"])
            self.screen.blit(tag, (65, 495 - tag.get_height() // 2))

            count = min(len(line), week.elapsed // TYPE_INTERVAL_MS)
            for idx, wrapped in enumerate(wrap_text(line[:count], self.fonts["body"], 1100)):
                draw_text_outlined(self.screen, self.fonts["body"], wrapped, (69, 530 + idx * 39))

            if count >= len(line):
                draw_next_arrow(self.screen, 1200, 610, pygame.time.get_ticks())

            draw_text(self.screen, self.fonts["small"], "Enter / 다음 : 계속", (54, 670), MUTED)
            self.button("next", "다음 ▶", mouse, primary=True)
        else:
            def button(key, title, mouse_pos, primary=False):
                self.button(key, title.replace("홈으로", "다음 이야기"), mouse_pos, primary)
            week.draw_prompt(self.screen, self.fonts, mouse, draw_panel, draw_text, button)

    def draw_ending(self, mouse):
        self.screen.blit(self.title_art, (0, 0))
        shade = pygame.Surface((W, H), pygame.SRCALPHA)
        shade.fill((12, 16, 31, 170))
        self.screen.blit(shade, (0, 0))
        self.skin.draw_panel(self.screen, (300, 110, 680, 450))
        draw_text_outlined(self.screen, self.fonts["large"], "여기까지의 이야기", (640, 165), GOLD, center=True)
        cpr = self.events.get("week11_cpr")
        if isinstance(cpr, dict) and cpr.get("outcome") == "gameover":
            draw_text(self.screen, self.fonts["small"], "[BAD ENDING] 사라진 파이썬 응용 · 폐강", (640, 205), (250, 147, 146), center=True)

        rows = []
        for number in WEEK_LIST:
            prefix = f"week{number}_"
            gained = sum(
                v.get("change", 0)
                for k, v in self.events.items()
                if k.startswith(prefix) and isinstance(v, dict)
            )
            if any(k.startswith(prefix) and "change" in v for k, v in self.events.items()):
                rows.append((f"{number}주차", gained))

        for index, (label, value) in enumerate(rows[:10]):
            col, row = divmod(index, 5)
            x = 370 + col * 290
            y = 235 + row * 30
            draw_text(self.screen, self.fonts["medium"], label, (x, y), CREAM)
            draw_text(self.screen, self.fonts["medium"], f"{value:+d}점", (x + 150, y), GOLD)

        pygame.draw.line(self.screen, GOLD, (370, 395), (910, 395), 2)
        draw_text(self.screen, self.fonts["body"], f"최종 교수님 호감도  {self.professor_affection} / 100", (640, 430), CREAM, center=True)
        self.button("ending_back", "타이틀로  ▶", mouse, primary=True)

    def draw(self):
        mouse = pygame.mouse.get_pos()
        if self.mode == "title":
            self.draw_title(mouse)
        elif self.mode == "week_story":
            self.draw_story_week(self.active_week, mouse)
        elif self.mode == "week_game":
            self.active_week.draw(self.screen)
            if self.current_week > 1:  # 1주차 수강신청 제외하고 독립형 게임에도 HUD 표시
    # 8주차·15주차 시험 푸는 중에는 숨기고, 나머지는 항상 오른쪽 위 끝에
                phase = getattr(self.active_week, "phase", "")
                if phase not in ("exam", "exam_title", "exam_play"):
                    self.draw_affection_hud(topright=(1252, 20))
        elif self.mode == "ending":
            self.draw_ending(mouse)
        pygame.display.flip()

    # ── 메인 루프 ──
    def run(self):
        running = True
        while running:
            elapsed_ms = self.clock.tick(FPS)

            for event in pygame.event.get():
                if event.type == pygame.QUIT:
                    running = False
                    continue

                # 전체화면 켜기/끄기: F11, 또는 ⌘+F(Mac) / Ctrl+F(Windows)
                if event.type == pygame.KEYDOWN and (
                    event.key == pygame.K_F11
                    or (event.key == pygame.K_f and event.mod & (pygame.KMOD_META | pygame.KMOD_CTRL))
                ):
                    pygame.display.toggle_fullscreen()
                    continue

                if self.mode == "week_story":
                    if event.type == pygame.KEYDOWN and event.key == pygame.K_ESCAPE:
                        self.mode = "title"
                    elif self.active_week.handle_event(event, self.buttons["next"]) == "complete":
                        self.week_completed()
                    continue

                if self.mode == "week_game":
                    if event.type == pygame.KEYDOWN and event.key == pygame.K_ESCAPE:
                        pygame.mixer.music.stop()   # 미니게임 음악이 타이틀까지 따라오지 않게
                        self.mode = "title"
                    else:
                        result = self.active_week.handle_event(event)
                        if result == "complete":
                            self.week_completed()
                        elif result == "gameover":
                            self.week_game_over()
                    continue

                if event.type == pygame.KEYDOWN and self.mode == "title" and self.confirm_reset:
                    if event.key == pygame.K_ESCAPE:
                        self.confirm_reset = False
                    continue

                if event.type == pygame.KEYDOWN:
                    if event.key == pygame.K_ESCAPE:
                        running = False
                    elif event.key in (pygame.K_RETURN, pygame.K_SPACE, pygame.K_RIGHT):
                        if self.mode == "title":
                            self.notice = ""
                            self.replay_story = False
                            self.start_next()
                        elif self.mode == "ending":
                            self.mode = "title"

                elif event.type == pygame.MOUSEBUTTONDOWN and event.button == 1:
                    point = event.pos
                    if self.mode == "title":
                        if self.confirm_reset:
                            if self.buttons["reset_yes"].collidepoint(point):
                                self.reset_game()
                            elif self.buttons["reset_no"].collidepoint(point):
                                self.confirm_reset = False
                        elif self.buttons["start"].collidepoint(point):
                            self.notice = ""
                            self.replay_story = False
                            self.start_next()
                        elif self.next_week >= 1 and self.buttons["revisit"].collidepoint(point):
                            self.replay_story = True
                            self.start_week(0)
                        elif self.next_week >= 1 and self.buttons["reset"].collidepoint(point):
                            self.confirm_reset = True
                    elif self.mode == "ending":
                        if self.buttons["ending_back"].collidepoint(point):
                            self.mode = "title"

            if self.mode in ("week_story", "week_game") and self.active_week:
                self.active_week.update(elapsed_ms)
            self.draw()

        self.save_progress()
        pygame.quit()


if __name__ == "__main__":
    Game().run()