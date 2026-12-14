import random
from pathlib import Path
import pygame
from ui_skin import UISkin, vertical_gradient, draw_text_outlined

W, H = 1280, 720
BG_TOP = (20, 22, 52)
BG_BOTTOM = (14, 18, 38)
ROW = (36, 44, 78)
ROW_HOVER = (52, 62, 104)
ROW_ACTIVE = (74, 70, 120)
BORDER = (100, 112, 160)
WHITE = (247, 249, 255)
MUTED = (176, 190, 215)
GOLD = (245, 211, 151)
TEAL = (105, 205, 178)
ORANGE = (255, 178, 102)
RED = (250, 120, 120)
DARK = (23, 29, 49)

# ──────────────────────────────────────────────
# 난이도 설정 (숫자만 바꿔도 난이도가 달라져요)
# ──────────────────────────────────────────────
TIME_LIMIT_MS = 12000        # 제한 시간 (보안문자 입력 시간 포함)
WRONG_COURSE_PENALTY_MS = 3000   # 다른 강의를 신청했을 때 깎이는 시간
WRONG_CAPTCHA_PENALTY_MS = 1500  # 보안문자를 틀렸을 때 깎이는 시간
TARGET_FILL_RANGE = (8.0, 9.5)   # 웅교수님 강의가 마감되기까지 걸리는 시간(초) - 매 판 랜덤
SPEED_JITTER = (0.85, 1.15)      # 다른 강의들의 신청 속도 변동 폭
CAPTCHA_LENGTH = 4               # 보안문자 자릿수

# (강의명, 담당교수, 강의코드, 시작 신청 인원, 정원, 초당 신청 증가량)
# 같은 이름의 강의, 같은 교수님의 다른 강의가 섞여 있어서 '강의명 + 교수님'을 둘 다 확인해야 해요.
COURSES = [
    ("컴퓨터개론", "김OO", "CS101", 0, 40, 4.5),
    ("웹프로그래밍", "박OO", "CS220", 0, 30, 4.5),
    ("자료구조", "이OO", "CS201", 0, 50, 3.5),
    ("인공지능 입문", "정OO", "CS305", 0, 45, 5.8),
    ("자료구조", "김OO", "CS345", 0, 40, 5.6),
    ("웹디자인", "박OO", "EM456", 0, 40, 5.1),
    ("파이썬 응용", "최웅", "CS130", 0, 40, 5.0),   # ← 진짜 목표 (속도는 reset에서 다시 정함)
    ("선형대수", "노OO", "ES539", 0, 40, 4.0),
    ("정보보호", "윤OO", "EY531", 0, 45, 4.5),
    ("파이썬 응용", "정OO", "CS132", 0, 40, 5.0),   # 함정: 이름은 같지만 교수님이 달라요
    ("파이썬 기초", "최웅", "CS110", 0, 40, 6.0),   # 함정: 교수님은 같지만 강의가 달라요
]

# 0부터 세므로 7번째 과목인 '파이썬 응용(최웅)'의 인덱스는 6입니다.
TARGET = 6


def write(screen, font, text, x, y, color=WHITE, center=False, midleft=False):
    image = font.render(str(text), True, color)
    if center:
        rect = image.get_rect(center=(x, y))
    elif midleft:
        rect = image.get_rect(midleft=(x, y))
    else:
        rect = image.get_rect(topleft=(x, y))
    screen.blit(image, rect)


def lerp_color(a, b, t):
    t = max(0.0, min(1.0, t))
    return tuple(int(a[i] + (b[i] - a[i]) * t) for i in range(3))


class RegistrationGame:
    """1주차 수강신청 게임 (난이도 상향판).

    진행 순서: 강의 찾기 → 선택 → '수강신청' 버튼(또는 Enter) → 보안문자 입력 → 성공!
    """

    def __init__(self, fonts):
        self.fonts = fonts
        self.skin = UISkin()
        self.start_button = pygame.Rect(450, 485, 380, 76)
        self.apply_button = pygame.Rect(945, 612, 280, 66)
        self.finish_button = pygame.Rect(460, 525, 360, 75)
        self.retry_button = pygame.Rect(460, 525, 360, 75)

        # 11개 과목이 720px 화면에 모두 들어오도록 줄 간격을 줄였습니다.
        self.course_rects = [
            pygame.Rect(74, 198 + i * 37, 1132, 34)
            for i in range(len(COURSES))
        ]

        # 배경은 한 번만 그려서 재사용 (매 프레임 그라데이션을 새로 만들지 않도록)
        self.bg = vertical_gradient((W, H), BG_TOP, BG_BOTTOM)
        self.header = vertical_gradient((W, 92), (52, 42, 92), (28, 30, 62))
        pygame.draw.line(self.header, GOLD, (0, 90), (W, 90), 3)
        self.count_font = pygame.font.Font(None, 260)
        self.audio_dir = Path(__file__).resolve().parent / "assets"
        self.beep = None
        try:
            pygame.mixer.music.stop()  # 오프닝 BGM 종료
            self.beep = pygame.mixer.Sound(str(self.audio_dir / "countdown_beep.wav"))
            self.beep.set_volume(0.65)
        except (pygame.error, OSError) as error:
            print("[1주차 효과음]", error)
        self.reset()

    def begin_countdown(self):
        self.state = "countdown"
        self.countdown_ms = 3000
        self.last_count = 3
        if self.beep:
            self.beep.play()

    def start_game_music(self):
        try:
            pygame.mixer.music.load(str(self.audio_dir / "registration_bgm.ogg"))
            pygame.mixer.music.set_volume(0.45)
            pygame.mixer.music.play(-1)
        except (pygame.error, OSError) as error:
            print("[1주차 BGM]", error)

    def stop_audio(self):
        if pygame.mixer.get_init():
            pygame.mixer.music.stop()
            if self.beep:
                self.beep.stop()

    # ──────────────────────────────────────────────
    # 상태 초기화
    # ──────────────────────────────────────────────
    def reset(self):
        self.stop_audio()
        self.state = "ready"  # ready -> countdown -> playing -> success/timeout
        self.selected = None  # 실제 COURSES 목록에서의 과목 번호
        self.countdown_ms = 3000
        self.remaining_ms = TIME_LIMIT_MS
        self.enrolled = [float(course[3]) for course in COURSES]

        # 매 판마다 신청 속도를 조금씩 바꾸고, 웅교수님 강의의 마감 시간도 랜덤으로 정한다.
        self.speeds = [
            course[5] * random.uniform(*SPEED_JITTER) for course in COURSES
        ]
        fill_time = random.uniform(*TARGET_FILL_RANGE)
        self.speeds[TARGET] = COURSES[TARGET][4] / fill_time

        self.course_order = list(range(len(COURSES)))
        random.shuffle(self.course_order)  # 재도전할 때마다 과목 순서 변경

        self.captcha_code = None   # 보안문자가 떠 있으면 문자열, 아니면 None
        self.captcha_input = ""
        self.captcha_image = None
        self.flash_ms = 0          # 실수했을 때 화면이 붉게 번쩍이는 시간
        self.attempts = 0          # 틀린 횟수(결과 화면 표시용)

        self.message = "최웅 교수님의 '파이썬 응용' 강의를 찾아서 신청해!"
        self.message_color = MUTED
        self.fail_reason = "제한 시간이 끝났어!"

    # ──────────────────────────────────────────────
    # 보안문자
    # ──────────────────────────────────────────────
    def new_captcha(self):
        self.captcha_code = "".join(random.choice("0123456789") for _ in range(CAPTCHA_LENGTH))
        self.captcha_input = ""
        self.captcha_image = self.make_captcha_image(self.captcha_code)

    def make_captcha_image(self, code):
        """숫자를 삐뚤빼뚤하게 그리고 방해선을 넣은 보안문자 그림을 만든다."""
        width, height = 272, 90
        surf = pygame.Surface((width, height))
        surf.fill((238, 233, 220))
        for _ in range(60):  # 잡티
            pygame.draw.circle(
                surf, lerp_color((190, 185, 170), (225, 220, 205), random.random()),
                (random.randint(0, width), random.randint(0, height)), random.randint(1, 3))
        for _ in range(5):   # 뒤쪽 방해선
            pygame.draw.line(
                surf, (random.randint(150, 200), random.randint(150, 200), random.randint(150, 210)),
                (random.randint(0, width), random.randint(0, height)),
                (random.randint(0, width), random.randint(0, height)), random.randint(1, 3))
        step = (width - 40) / len(code)
        for i, ch in enumerate(code):
            glyph = self.fonts["large"].render(ch, True, (
                random.randint(20, 90), random.randint(20, 90), random.randint(40, 120)))
            glyph = pygame.transform.rotate(glyph, random.uniform(-24, 24))
            x = 24 + i * step + random.randint(-3, 3)
            y = height // 2 + random.randint(-7, 7) - glyph.get_height() // 2
            surf.blit(glyph, (x, y))
        for _ in range(3):   # 앞쪽 방해선 (글자를 가로지름)
            pygame.draw.line(
                surf, (random.randint(60, 140), random.randint(60, 140), random.randint(80, 160)),
                (0, random.randint(15, height - 15)),
                (width, random.randint(15, height - 15)), 2)
        pygame.draw.rect(surf, (120, 112, 100), surf.get_rect(), 3)
        return surf

    # ──────────────────────────────────────────────
    # 입력 처리
    # ──────────────────────────────────────────────
    def penalty(self, ms, message):
        self.remaining_ms = max(0, self.remaining_ms - ms)
        self.message = message
        self.message_color = RED
        self.flash_ms = 350
        self.attempts += 1
        if self.remaining_ms == 0:
            self.state = "timeout"
            self.fail_reason = "제한 시간이 끝났어!"

    def try_apply(self):
        """'수강신청' 버튼 / Enter."""
        if self.captcha_code is not None:
            return
        if self.selected is None:
            self.message = "먼저 신청할 강의를 선택해 줘!"
            self.message_color = ORANGE
        elif self.selected == TARGET:
            if self.enrolled[TARGET] >= COURSES[TARGET][4]:
                self.state = "timeout"
                self.fail_reason = "웅교수님 강의가 이미 마감됐어!"
            else:
                self.new_captcha()   # 맞는 강의라면 보안문자를 통과해야 신청이 끝난다
                self.message = "보안문자를 입력해! 숫자 4자리!"
                self.message_color = GOLD
        else:
            self.penalty(WRONG_COURSE_PENALTY_MS, "다른 강의야! 3초가 차감됐어. 이름과 교수님을 다시 확인해!")
            self.selected = None

    def submit_captcha(self):
        if self.captcha_input == self.captcha_code:
            self.captcha_code = None
            self.state = "success"
            self.message = "수강신청 성공! 웅교수님의 수업을 듣게 됐다!"
            self.message_color = GOLD
        elif self.state == "playing":
            self.penalty(WRONG_CAPTCHA_PENALTY_MS, "보안문자가 틀렸어! 1.5초 차감, 새 문자가 나왔어!")
            if self.state == "playing":
                self.new_captcha()

    def handle_event(self, event):
        """메인에서 이벤트를 전달받습니다. 성공 후 완료하면 'complete'를 반환합니다."""
        if event.type == pygame.KEYDOWN:
            if self.state == "playing" and self.captcha_code is not None:
                if event.key == pygame.K_BACKSPACE:
                    self.captcha_input = self.captcha_input[:-1]
                else:
                    typed = event.unicode
                    if len(typed) == 1 and typed in "0123456789" and len(self.captcha_input) < CAPTCHA_LENGTH:
                        self.captcha_input += typed
                        if len(self.captcha_input) == CAPTCHA_LENGTH:
                            self.submit_captcha()
                return None

            if event.key in (pygame.K_RETURN, pygame.K_SPACE, pygame.K_KP_ENTER):
                if self.state == "ready":
                    self.begin_countdown()
                elif self.state == "playing":
                    self.try_apply()
                elif self.state == "timeout":
                    self.reset()
                elif self.state == "success":
                    return "complete"

        if event.type != pygame.MOUSEBUTTONDOWN or event.button != 1:
            return None

        pos = event.pos
        if self.state == "ready" and self.start_button.collidepoint(pos):
            self.begin_countdown()
        elif self.state == "playing":
            if self.captcha_code is not None:
                return None  # 보안문자 창이 떠 있는 동안에는 키보드 입력만 받는다
            for row_index, rect in enumerate(self.course_rects):
                if rect.collidepoint(pos):
                    self.selected = self.course_order[row_index]
                    course = COURSES[self.selected]
                    self.message = f"선택한 강의: {course[0]} / {course[1]}   (Enter 또는 수강신청 버튼)"
                    self.message_color = MUTED
                    break
            if self.apply_button.collidepoint(pos):
                self.try_apply()
        elif self.state == "timeout" and self.retry_button.collidepoint(pos):
            self.reset()
        elif self.state == "success" and self.finish_button.collidepoint(pos):
            return "complete"
        return None

    # ──────────────────────────────────────────────
    # 갱신
    # ──────────────────────────────────────────────
    def update(self, elapsed_ms):
        if self.flash_ms > 0:
            self.flash_ms = max(0, self.flash_ms - elapsed_ms)

        if self.state == "countdown":
            self.countdown_ms -= elapsed_ms
            if self.countdown_ms <= 0:
                self.state = "playing"
                self.start_game_music()
            else:
                count = (self.countdown_ms + 999) // 1000
                if count != self.last_count:
                    self.last_count = count
                    if self.beep:
                        self.beep.play()
        elif self.state == "playing":
            self.remaining_ms = max(0, self.remaining_ms - elapsed_ms)

            # 신청 인원이 매 프레임 조금씩 증가하고, 정원에 도달하면 멈춥니다.
            elapsed_seconds = elapsed_ms / 1000.0
            for i, course in enumerate(COURSES):
                capacity = course[4]
                self.enrolled[i] = min(capacity, self.enrolled[i] + self.speeds[i] * elapsed_seconds)

            if self.enrolled[TARGET] >= COURSES[TARGET][4]:
                self.state = "timeout"
                self.fail_reason = "웅교수님 강의가 마감됐어!"
            elif self.remaining_ms == 0:
                self.state = "timeout"
                self.fail_reason = "제한 시간이 끝났어!"

        if self.state in ("success", "timeout") and pygame.mixer.get_init() and pygame.mixer.music.get_busy():
            pygame.mixer.music.stop()

    # ──────────────────────────────────────────────
    # 그리기
    # ──────────────────────────────────────────────
    def draw(self, screen):
        f = self.fonts
        mouse = pygame.mouse.get_pos()
        screen.blit(self.bg, (0, 0))
        screen.blit(self.header, (0, 0))
        draw_text_outlined(screen, f["large"], "K-ACADEMY  |  수강신청", (74, 20), GOLD, width=1, shadow=False)
        write(screen, f["small"], "1주차 · 수강신청 전쟁", 600, 36, MUTED)

        write(screen, f["medium"], "개설 강좌 목록", 74, 108)
        self.draw_timer(screen)

        write(screen, f["small"], "강의명", 97, 166, MUTED)
        write(screen, f["small"], "담당교수", 625, 166, MUTED)
        write(screen, f["small"], "강의코드", 858, 166, MUTED)
        write(screen, f["small"], "신청 현황", 1050, 166, MUTED)

        playing = self.state == "playing"

        # 화면에 표시하는 순서는 섞지만, 실제 과목 정보와 정답 번호는 유지합니다.
        for row_index, course_index in enumerate(self.course_order):
            course, professor, code, _, capacity, _ = COURSES[course_index]
            rect = self.course_rects[row_index]
            active = self.selected == course_index
            hover = playing and self.captcha_code is None and rect.collidepoint(mouse)
            current = min(capacity, int(self.enrolled[course_index]))
            full = current >= capacity
            ratio = current / capacity
            quota = f"{current} / {capacity}" + ("  마감" if full else "")

            color = ROW_ACTIVE if active else (ROW_HOVER if hover else ROW)
            pygame.draw.rect(screen, color, rect, border_radius=9)
            pygame.draw.rect(screen, GOLD if active else BORDER, rect, 2, border_radius=9)

            # 신청 현황 막대: 차오를수록 초록 → 주황 → 빨강 (정답 과목도 똑같이 표시)
            bar = pygame.Rect(rect.x + 8, rect.bottom - 6, int((rect.w - 16) * ratio), 3)
            if bar.w > 0:
                bar_color = lerp_color(TEAL, ORANGE, (ratio - 0.4) / 0.4) if ratio < 0.8 \
                    else lerp_color(ORANGE, RED, (ratio - 0.8) / 0.2)
                pygame.draw.rect(screen, bar_color, bar, border_radius=2)

            cy = rect.centery - 2
            write(screen, f["medium"], course, rect.x + 23, cy, (GOLD if active else WHITE), midleft=True)
            write(screen, f["medium"], professor, rect.x + 550, cy, (GOLD if active else WHITE), midleft=True)
            write(screen, f["small"], code, rect.x + 785, cy, MUTED, midleft=True)
            write(screen, f["small"], quota, rect.x + 990, cy,
                  RED if full else (ORANGE if ratio >= 0.8 else TEAL), midleft=True)

        write(screen, f["small"], self.message, 75, 646, self.message_color, midleft=True)
        self.skin.draw_button(screen, self.apply_button, "수강신청", f["medium"], mouse, primary=playing and self.selected is not None)

        if self.flash_ms > 0:  # 실수했을 때 화면 테두리가 붉게 번쩍
            flash = pygame.Surface((W, H), pygame.SRCALPHA)
            flash.fill((255, 60, 60, int(90 * self.flash_ms / 350)))
            screen.blit(flash, (0, 0))

        if self.captcha_code is not None and self.state == "playing":
            self.draw_captcha(screen)

        if self.state in ("ready", "countdown", "success", "timeout"):
            self.draw_overlay(screen, mouse)

    def draw_timer(self, screen):
        """오른쪽 위 남은 시간 + 헤더 아래 줄어드는 막대."""
        if self.state not in ("playing", "countdown"):
            return
        f = self.fonts
        seconds = self.remaining_ms / 1000
        urgent = self.state == "playing" and seconds <= 3
        blink = urgent and (pygame.time.get_ticks() // 200) % 2 == 0
        color = RED if urgent else GOLD
        write(screen, f["medium"], f"남은 시간  {seconds:04.1f}초", 540, 108, RED if blink else color)
        bar_w = int((W - 148) * self.remaining_ms / TIME_LIMIT_MS)
        pygame.draw.rect(screen, (30, 34, 60), (74, 148, W - 148, 6), border_radius=3)
        if bar_w > 0:
            pygame.draw.rect(screen, color, (74, 148, bar_w, 6), border_radius=3)

    def draw_captcha(self, screen):
        f = self.fonts
        shade = pygame.Surface((W, H), pygame.SRCALPHA)
        shade.fill((10, 14, 28, 170))
        screen.blit(shade, (0, 0))
        box = pygame.Rect(0, 0, 520, 330)
        box.center = (W // 2, 360)
        self.skin.draw_panel(screen, box)
        draw_text_outlined(screen, f["medium"], "보안문자 입력", (box.centerx, box.y + 42), GOLD, center=True)
        screen.blit(self.captcha_image, self.captcha_image.get_rect(center=(box.centerx, box.y + 120)))

        # 입력 칸 4개
        slot_w, gap = 56, 14
        total = CAPTCHA_LENGTH * slot_w + (CAPTCHA_LENGTH - 1) * gap
        x0 = box.centerx - total // 2
        for i in range(CAPTCHA_LENGTH):
            slot = pygame.Rect(x0 + i * (slot_w + gap), box.y + 188, slot_w, 64)
            pygame.draw.rect(screen, (22, 28, 52), slot, border_radius=10)
            filled = i < len(self.captcha_input)
            current = i == len(self.captcha_input)
            pygame.draw.rect(screen, GOLD if (filled or current) else BORDER, slot, 2, border_radius=10)
            if filled:
                write(screen, f["large"], self.captcha_input[i], slot.centerx, slot.centery, WHITE, center=True)
        write(screen, f["small"], "숫자 4자리를 입력하세요  (Backspace: 지우기)", box.centerx, box.y + 288, MUTED, center=True)

    def draw_overlay(self, screen, mouse):
        f = self.fonts
        shade = pygame.Surface((W, H), pygame.SRCALPHA)
        shade.fill((12, 16, 31, 206))
        screen.blit(shade, (0, 0))
        self.skin.draw_panel(screen, pygame.Rect(280, 216, 720, 400))

        if self.state == "ready":
            draw_text_outlined(screen, f["large"], "운명의 수강신청", (640, 286), GOLD, center=True)
            write(screen, f["medium"], "최웅 교수님의 '파이썬 응용'을 12초 안에 신청하자!", 640, 345, WHITE, center=True)
            write(screen, f["small"], "이름이 같은 강의, 같은 교수님의 다른 강의에 속지 마!", 640, 389, MUTED, center=True)
            write(screen, f["small"], "신청 후엔 보안문자까지 입력해야 해. 신청 인원은 계속 늘어나!", 640, 421, MUTED, center=True)
            self.skin.draw_button(screen, self.start_button, "수강신청 시작  ▶", f["body"], mouse, primary=True)
        elif self.state == "countdown":
            count = max(1, (self.countdown_ms + 999) // 1000)
            draw_text_outlined(screen, f["large"], "수강신청 시작까지", (640, 308), WHITE, center=True)
            draw_text_outlined(screen, self.count_font, str(count), (640, 454), GOLD, center=True, width=4)
        elif self.state == "success":
            course, professor, code, _, capacity, _ = COURSES[TARGET]
            draw_text_outlined(screen, f["medium"], "수강신청 결과", (640, 253), GOLD, center=True)
            draw_text_outlined(screen, f["large"], "수강신청 성공!", (640, 308), TEAL, center=True)
            pygame.draw.rect(screen, (22, 35, 60), (345, 350, 590, 145), border_radius=14)
            pygame.draw.rect(screen, BORDER, (345, 350, 590, 145), 2, border_radius=14)
            write(screen, f["small"], "강의명", 378, 365, MUTED)
            write(screen, f["medium"], course, 560, 361)
            write(screen, f["small"], "담당교수", 378, 406, MUTED)
            write(screen, f["medium"], professor, 560, 402)
            write(screen, f["small"], "강의코드", 378, 447, MUTED)
            write(screen, f["medium"], code, 560, 443)
            write(screen, f["small"], f"남은 시간 {self.remaining_ms / 1000:.1f}초  ·  실수 {self.attempts}회",
                  640, 508, MUTED, center=True)
            self.skin.draw_button(screen, self.finish_button, "다음 이야기로  ▶", f["body"], mouse, primary=True)
        elif self.state == "timeout":
            draw_text_outlined(screen, f["large"], "수강신청 실패!", (640, 310), RED, center=True)
            write(screen, f["medium"], self.fail_reason, 640, 398, WHITE, center=True)
            self.skin.draw_button(screen, self.retry_button, "재도전  ▶", f["body"], mouse, primary=True)

MODE = "game"
Week1 = RegistrationGame