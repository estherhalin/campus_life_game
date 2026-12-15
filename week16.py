"""
16주차 에피소드: 운명의 성적 발표일 & 최종 점수 영수증 (week16.py)
- 메인 연동: main.py가 Week16 클래스를 불러와 실행 (MODE = "game")
- 단독 테스트: python week16.py
"""
import os
import unicodedata
from pathlib import Path
import pygame
from ui_skin import UISkin, draw_text_outlined, draw_next_arrow

MODE = "game"
TITLE = "운명의 성적 발표일"

# ──────────────────────────────────────────────
# 1. 기본 설정
# ──────────────────────────────────────────────
SCREEN_W, SCREEN_H, ART_H = 1280, 720, 470
FPS = 60
TYPE_INTERVAL_MS = 40

BASE_DIR = Path(__file__).resolve().parent
SEARCH_DIRS = [
    BASE_DIR / "assets",
    BASE_DIR / "assets" / "16주차",
    BASE_DIR / "assets" / "6주차_스토리",
    BASE_DIR,
]
CUSTOM_FONT_NAME = "6주차_글씨체.ttf"

DARK = (23, 29, 49)
GOLD = (241, 209, 157)
CREAM = (251, 248, 241)
MUTED = (174, 184, 204)
RED = (240, 105, 110)
GREEN = (105, 220, 155)
BLUE = (125, 185, 255)
PURPLE = (210, 145, 255)

# 영수증 색상 팔레트 (week9.py와 통일)
PAPER = (248, 244, 232)
PAPER_SHADOW = (12, 15, 28)
INK = (36, 34, 42)
INK_MUTED = (115, 110, 102)
INK_PLUS = (32, 138, 76)
INK_MINUS = (204, 58, 58)


# ──────────────────────────────────────────────
# 2. 호감도 → 성적 및 엔딩 판정
# ──────────────────────────────────────────────
def evaluate_ending(affection):
    """최종 호감도(0~100)에 따라 (학점, 엔딩타입, 엔딩제목, 강조색)을 반환한다."""
    if affection >= 100:
        return "A+", "hidden", "[HIDDEN ENDING] 최웅 교수님의 선택", (135, 65, 195)
    elif affection >= 91:
        return "A+", "happy", "[HAPPY ENDING] 전설의 수업을 정복하다", INK_PLUS
    elif affection >= 81:
        return "A", "happy", "[HAPPY ENDING] 전설의 수업을 정복하다", INK_PLUS
    elif affection >= 71:
        return "B+", "normal", "[NORMAL ENDING] 평범한 한 학기의 끝", (45, 110, 195)
    elif affection >= 51:
        return "B", "normal", "[NORMAL ENDING] 평범한 한 학기의 끝", (45, 110, 195)
    elif affection >= 31:
        return "C+", "normal", "[NORMAL ENDING] 평범한 한 학기의 끝", (195, 115, 25)
    elif affection >= 11:
        return "C", "normal", "[NORMAL ENDING] 평범한 한 학기의 끝", (195, 115, 25)
    else:
        return "F", "bad", "[BAD ENDING] 무한 루프: 재수강", INK_MINUS

#=================================================직접 작성 시작 부분==================================================
def build_scenes(affection):
    """최종 호감도에 맞는 16주차 전체 대본(공통 도입부 + 분기 엔딩)을 생성한다."""
    grade, ending_type, _, _ = evaluate_ending(affection)

    intro = [
        {
            "title": "운명의 성적 발표일",
            "image": "week16_intro.png",
            "talk": [
                ("내레이션", "기말고사가 끝나고 일주일 뒤, 드디어 운명의 성적 발표 날이 밝았다."),
                ("나", "후…… 오전 10시 정각. 이제 새로고침만 누르면 이번 학기 모든 노력이 숫자로 나온다."),
                ("나", "수강신청 전쟁부터 첫 수업 지각, 이공관 전력 질주, 심폐소생술까지…… 진짜 다사다난했어."),
                ("나", "제발…… 웅교수님, 저에게 자비를……!"),
                ("내레이션", "떨리는 손으로 마우스를 클릭했다. 화면에 '파이썬 응용' 최종 성적이 떠올랐다."),
            ],
        },
    ]

    if ending_type == "bad":
        branch = [
            {
                "title": "충격의 성적표",
                "image": "week16_bad.png",
                "talk": [
                    ("나", "……어?"),
                    ("나", "잠깐, 내 눈이 잘못된 건가? 이거 알파벳…… F 맞아?!"),
                    ("내레이션", "모니터 화면 한가운데, 새빨간 글씨로 선명하게 박힌 'F'가 나를 비웃듯 반짝이고 있었다."),
                    ("나", "말도 안 돼…… 나름대로 뛰어다니고 시험도 봤는데……!"),
                ],
            },
            {
                "title": "무너진 자취방",
                "image": "week16_bad.png",
                "talk": [
                    ("내레이션", "그 순간, 포털 알림창에 교수님의 짧은 피드백 메시지가 떴다."),
                    ("최웅 교수님", "아쉽지만 기준에 미달했습니다. 다음 학기 재수강 때 다시 보죠."),
                    ("나", "안 돼…… 내 학점…… 내 장학금…… 내 방학……!!"),
                    ("내레이션", "나는 그대로 책상 위에 엎드려 절망했다. 나의 파이썬 응용은 아직 탈출 조건을 찾지 못했다."),
                ],
            },
        ]

    elif ending_type == "normal":
        if grade in ("C", "C+"):
            reaction = "휴, 그래도 F는 면했네…… 재수강 안 하는 게 어디야."
        else:
            reaction = "나쁘지 않네! A를 노렸는데 조금 아쉽긴 하지만…… 이 정도면 선방했지."

        branch = [
            {
                "title": "성적 확인",
                "image": "week16_normal_1.png",
                "talk": [
                    ("나", f"음…… 최종 성적은 {grade} 구나."),
                    ("나", reaction),
                    ("내레이션", "극적인 반전도, 대참사도 없는 적당히 무난한 결과였다."),
                ],
            },
            {
                "title": "방학 직전의 캠퍼스",
                "image": "week16_normal.png",
                "talk": [
                    ("친구", "야, 성적 나왔더라! 너 웅교수님 수업 어땠어?"),
                    ("나", "그냥저냥 무난하게 끝났어. 다음 학기엔 좀 더 열심히 해야지."),
                    ("내레이션", "캠퍼스를 나서다 저 멀리 지나가는 최웅 교수님과 눈이 마주쳤다. 교수님은 가볍게 고개를 끄덕여 주셨다."),
                    ("최웅 교수님", "한 학기 동안 수고했습니다. 방학 잘 보내세요."),
                    ("나", "감사합니다, 교수님!"),
                    ("내레이션", "그렇게 나의 평범하고도 무난한 한 학기가 조용히 막을 내렸다."),
                ],
            },
        ]

    elif ending_type == "happy":
        branch = [
            {
                "title": "환호성",
                "image": "week16_happy_1.png",
                "talk": [
                    ("나", f"헉……!! {grade} 다!!"),
                    ("나", f"진짜 해냈어!! 그 어렵다는 웅교수님 수업에서 {grade} 를 받다니!!"),
                    ("내레이션", "첫 수업 지각으로 바닥까지 떨어졌던 호감도를 생각하면 기적 같은 역전승이었다."),
                ],
            },
            {
                "title": "캠퍼스 산책로",
                "image": "week16_happy.png",
                "talk": [
                    ("내레이션", "기분 좋게 짐을 챙겨 캠퍼스를 걷고 있는데, 누군가 내 이름을 불렀다."),
                    ("최웅 교수님", "잠깐, 학생. 이번 학기 성적은 확인했나요?"),
                    ("나", "네, 교수님! 정말 감사합니다!!"),
                    ("최웅 교수님", "처음엔 첫 수업부터 지각해서 걱정했는데, 갈수록 눈부시게 성장하더군요. 정말 훌륭했습니다."),
                    ("내레이션", "교수님이 환하게 웃으며 엄지를 치켜세워 주셨다. 뒤로 또다시 후광이 비치는 것 같았다."),
                    ("나", "(열심히 버틴 보람이 있어…… 최고의 한 학기였다!)"),
                ],
            },
        ]

    else:  # hidden (호감도 100점)
        branch = [
            {
                "title": "완벽한 A+와 의문의 연락",
                "image": "week16_happy_1.png",
                "talk": [
                    ("나", "A+!! 그것도 완벽한 만점 페이스……!")
                ],
            },
            {
                "title": "완벽한 A+와 의문의 연락",
                "image": "week16_hidden_1.png",
                "talk": [
                    ("내레이션", "기쁨을 만끽하던 그때, 휴대폰으로 최웅 교수님의 메시지가 도착했다."),
                    ("최웅 교수님", "시간 괜찮으면 잠깐 내 연구실로 올 수 있겠나? 할 이야기가 있네."),
                    ("나", "어? 교수님이 직접 연구실로 부르셨다고?!"),
                ],
            },
            {
                "title": "최웅 교수님의 연구실",
                "image": "week16_hidden.png",
                "talk": [
                    ("내레이션", "두근거리는 마음으로 연구실 문을 열자, 교수님이 따뜻한 커피를 건네며 미소 지으셨다."),
                    ("최웅 교수님", "앉게. 이번 학기 내내 자네를 지켜봤는데…… 실력도, 위기 대처 능력도, 열정도 단연 최고였어."),
                    ("나", "과찬이십니다, 교수님……!"),
                    ("최웅 교수님", "그래서 말인데…… 자네, 다음 학기부터 내 연구실에 들어오지 않겠나?"),
                    ("나", "네?! 교수님 연구실이요?!"),
                    ("최웅 교수님", "자네 같은 인재와 함께 연구하면 정말 재밌을 것 같거든. 어때, 나와 같이 해보겠나?"),
                    ("나", "(잠깐…… 이거 영광의 학부연구생…… 아니, 대학원생 루트인가?!)"),
                    ("나", "……좋습니다, 교수님! 열심히 하겠습니다!!"),
                    ("내레이션", "그렇게 나는 '웅교수님의 낙제생'에서 '웅교수님의 수제자'가 되었다. 나의 진짜 파이썬 라이프는 이제부터 시작이다!"),
                ],
            },
        ]

    return intro + branch
#=====================================================================직접 작성 끝 부분===============================================================

# ──────────────────────────────────────────────
# 3. 도우미 함수
# ──────────────────────────────────────────────
def nfc(text):
    return unicodedata.normalize("NFC", text)


def find_asset_file(filename):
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


def find_font_file(filename):
    found = find_asset_file(filename)
    if found:
        return found
    for name in ("malgungothic", "malgun gothic", "nanumgothic", "notosanscjkkr", "applegothic"):
        path = pygame.font.match_font(name)
        if path:
            return path
    if os.name == "nt":
        path = Path(os.environ.get("WINDIR", "C:/Windows")) / "Fonts" / "malgun.ttf"
        if path.exists():
            return str(path)
    return None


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


def draw_dashed_line(surface, color, x1, x2, y, dash=8, gap=5, width=2):
    x = x1
    while x < x2:
        pygame.draw.line(surface, color, (x, y), (min(x + dash, x2), y), width)
        x += dash + gap


def draw_receipt_paper(surface, rect):
    """위아래 톱니 모양이 있는 영수증 종이를 그린다."""
    tooth_w, tooth_h = 14, 8
    pygame.draw.rect(surface, PAPER_SHADOW, rect.move(10, 12))
    pygame.draw.rect(surface, PAPER, rect)

    x = rect.left
    while x < rect.right:
        nx = min(x + tooth_w, rect.right)
        mid = (x + nx) // 2
        pygame.draw.polygon(surface, PAPER, [(x, rect.top), (mid, rect.top - tooth_h), (nx, rect.top)])
        pygame.draw.polygon(surface, PAPER, [(x, rect.bottom), (mid, rect.bottom + tooth_h), (nx, rect.bottom)])
        x = nx


# ──────────────────────────────────────────────
# 4. 16주차 클래스 (main.py 연동)
# ──────────────────────────────────────────────
class Week16:
    def __init__(self, state=None, fonts=None, load_image=None):
        self.state = state
        self.fonts = fonts or self._default_fonts()
        self.skin = UISkin()

        # 영수증 전용 폰트 (6주차_글씨체.ttf)
        r_font = find_font_file(CUSTOM_FONT_NAME)
        self.r_fonts = {
            "tiny": pygame.font.Font(r_font, 14),
            "small": pygame.font.Font(r_font, 18),
            "medium": pygame.font.Font(r_font, 21),
            "large": pygame.font.Font(r_font, 28),
            "total": pygame.font.Font(r_font, 32),
        }

        self.affection = self.state.professor_affection if self.state else 50
        self.grade, self.ending_type, self.ending_title, self.ending_color = evaluate_ending(self.affection)
        self.scenes = build_scenes(self.affection)
        self.receipt_items = self._build_receipt_items()

        self._img_cache = {}
        self.receipt_rect = pygame.Rect(350, 36, 580, 648)
        self.buttons = {
            "previous": pygame.Rect(899, 653, 150, 51),
            "next": pygame.Rect(1060, 653, 174, 51),
            "finish": pygame.Rect(970, 625, 270, 58),  # 우측 하단 '타이틀로 ▶' 버튼
        }

        self.phase = "story"  # story -> receipt
        self.scene_index = 0
        self.dialogue_index = 0
        self.visible_chars = 0
        self.type_elapsed_ms = 0

        # 영수증 출력 애니메이션
        self.print_progress = 0.0
        self.print_speed = 0.0018

    def _default_fonts(self):
        path = find_font_file("")
        return {
            "small": pygame.font.Font(path, 21),
            "medium": pygame.font.Font(path, 25),
            "body": pygame.font.Font(path, 31),
            "large": pygame.font.Font(path, 40),
            "hud": pygame.font.Font(path, 15),
        }

    def _build_receipt_items(self):
        """1~15주차 기록을 ScoreState.completed_events에서 읽어 영수증 항목으로 정리한다."""
        events = self.state.completed_events if self.state else {}
        items = []

        # 1주차 수강신청
        items.append(("01주차  수강신청", "수강신청 성공", None))

        # 2주차 지각 + 대답
        late = events.get("week2_late")
        reply = events.get("week2_reply")
        w2_change = (late.get("change", 0) if isinstance(late, dict) else 0) + (
            reply.get("change", 0) if isinstance(reply, dict) else 0
        )
        w2_detail = f"지각 {late.get('change', 0):+d} / 대답 {reply.get('change', 0):+d}" if (late or reply) else "기록 없음"
        items.append(("02주차  첫 수업 지각", w2_detail, w2_change if (late or reply) else None))

        # 4주차 돌발질문
        w4 = events.get("week4_answer")
        if isinstance(w4, dict):
            w4_detail = "퀴즈 정답!" if w4.get("correct") else "퀴즈 오답"
            items.append(("04주차  돌발질문", w4_detail, w4.get("change", 0)))
        else:
            items.append(("04주차  돌발질문", "기록 없음", None))

        # 6주차 이공관 질주
        w6 = events.get("week6_run") or events.get("week6_score")
        if isinstance(w6, dict):
            avoided, row = w6.get("avoided"), w6.get("row")
            w6_detail = f"피함 {avoided}/20 · {row}번째 줄" if (avoided is not None and row is not None) else "이공관 도착 완료"
            items.append(("06주차  이공관 질주", w6_detail, w6.get("change", 0)))
        else:
            items.append(("06주차  이공관 질주", "기록 없음", None))

        # 8주차 중간고사
        w8 = events.get("week8_midterm") or events.get("week8_score")
        if isinstance(w8, dict):
            score = w8.get("score", w8.get("change", 0))
            max_s = w8.get("max_score", 25)
            items.append(("08주차  중간고사", f"시험 성적 {score} / {max_s}점", w8.get("change", 0)))
        else:
            items.append(("08주차  중간고사", "기록 없음", None))

        # 11주차 심폐소생술
        w11 = events.get("week11_cpr") or events.get("week11_score")
        if isinstance(w11, dict):
            score = w11.get("score")
            w11_detail = f"리듬 점수 {score:.1f} / 100점" if isinstance(score, (int, float)) else "심폐소생술 완료"
            items.append(("11주차  심폐소생술", w11_detail, w11.get("change", 0)))
        else:
            items.append(("11주차  심폐소생술", "기록 없음", None))

        # 15주차 기말고사
        w15 = events.get("week15_exam") or events.get("week15_score")
        if isinstance(w15, dict):
            score = w15.get("score")
            w15_detail = f"시험 성적 {score} / 100점" if score is not None else "기말고사 완료"
            items.append(("15주차  기말고사", w15_detail, w15.get("change", 0)))
        else:
            items.append(("15주차  기말고사", "기록 없음", None))

        return items

    def _get_image(self, filename):
        if not filename:
            return None
        if filename not in self._img_cache:
            path = find_asset_file(filename)
            if path and os.path.exists(path):
                try:
                    raw = pygame.image.load(path).convert()
                    self._img_cache[filename] = pygame.transform.smoothscale(raw, (SCREEN_W, ART_H))
                except pygame.error:
                    self._img_cache[filename] = None
            else:
                self._img_cache[filename] = None
        return self._img_cache[filename]

    def _current_line_text(self):
        return self.scenes[self.scene_index]["talk"][self.dialogue_index][1]

    def _restart_typing(self):
        self.visible_chars = 0
        self.type_elapsed_ms = 0

    def _story_next(self):
        line_text = self._current_line_text()
        if self.visible_chars < len(line_text):
            self.visible_chars = len(line_text)
            self.type_elapsed_ms = 0
            return

        talk = self.scenes[self.scene_index]["talk"]
        if self.dialogue_index + 1 < len(talk):
            self.dialogue_index += 1
            self._restart_typing()
        elif self.scene_index + 1 < len(self.scenes):
            self.scene_index += 1
            self.dialogue_index = 0
            self._restart_typing()
        else:
            self.print_progress = 0.0
            self.phase = "receipt"

    def _story_prev(self):
        if self.dialogue_index > 0:
            self.dialogue_index -= 1
            self._restart_typing()
        elif self.scene_index > 0:
            self.scene_index -= 1
            self.dialogue_index = len(self.scenes[self.scene_index]["talk"]) - 1
            self._restart_typing()

    # ── main.py 연동 메서드 ──
    def handle_event(self, event):
        clicked = event.type == pygame.MOUSEBUTTONDOWN and event.button == 1
        key = event.key if event.type == pygame.KEYDOWN else None

        if self.phase == "story":
            if key in (pygame.K_RETURN, pygame.K_SPACE, pygame.K_RIGHT):
                self._story_next()
            elif key == pygame.K_LEFT:
                self._story_prev()
            elif clicked:
                if self.buttons["next"].collidepoint(event.pos):
                    self._story_next()
                elif self.buttons["previous"].collidepoint(event.pos):
                    self._story_prev()

        elif self.phase == "receipt":
            if key in (pygame.K_RETURN, pygame.K_SPACE):
                if self.print_progress < 1.0:
                    self.print_progress = 1.0
                    return None
                return "complete"
            if clicked:
                if self.print_progress < 1.0:
                    self.print_progress = 1.0
                    return None
                if self.buttons["finish"].collidepoint(event.pos):
                    return "complete"

        return None

    def update(self, elapsed_ms):
        if self.phase == "story":
            total = len(self._current_line_text())
            if self.visible_chars < total:
                self.type_elapsed_ms += elapsed_ms
                added = self.type_elapsed_ms // TYPE_INTERVAL_MS
                if added:
                    self.visible_chars = min(total, self.visible_chars + added)
                    self.type_elapsed_ms %= TYPE_INTERVAL_MS
        elif self.phase == "receipt":
            if self.print_progress < 1.0:
                self.print_progress = min(1.0, self.print_progress + elapsed_ms * self.print_speed)

    def draw(self, screen):
        mouse = pygame.mouse.get_pos()
        if self.phase == "story":
            self._draw_story(screen, mouse)
        else:
            self._draw_receipt(screen, mouse)

    def _draw_story(self, screen, mouse):
        scene = self.scenes[self.scene_index]
        speaker, line = scene["talk"][self.dialogue_index]

        img = self._get_image(scene.get("image", ""))
        if img:
            screen.blit(img, (0, 0))
        else:
            pygame.draw.rect(screen, (34, 40, 64), (0, 0, SCREEN_W, ART_H))
            draw_text_outlined(screen, self.fonts["large"], scene["title"], (SCREEN_W // 2, ART_H // 2 - 15), GOLD, center=True)
            draw_text(screen, self.fonts["small"], f"(assets/{scene.get('image', '')} 이미지를 넣으면 표시됩니다)", (SCREEN_W // 2, ART_H // 2 + 35), MUTED, center=True)

        self.skin.draw_panel(screen, (28, 24, 150, 46), radius=12)
        draw_text(screen, self.fonts["medium"], "16주차", (103, 45), GOLD, center=True)

        pygame.draw.rect(screen, DARK, (0, ART_H, SCREEN_W, SCREEN_H - ART_H))
        pygame.draw.line(screen, GOLD, (0, ART_H), (SCREEN_W, ART_H), 3)

        self.skin.draw_panel(screen, (44, 495, 1192, 144))
        tag = self.skin.nameplate(speaker, self.fonts["medium"])
        screen.blit(tag, (65, 495 - tag.get_height() // 2))
        draw_text(screen, self.fonts["small"], f"대사 {self.dialogue_index + 1}/{len(scene['talk'])}", (1100, 518), MUTED)

        for idx, wrapped in enumerate(wrap_text(line[:self.visible_chars], self.fonts["body"], 1100)):
            draw_text_outlined(screen, self.fonts["body"], wrapped, (69, 530 + idx * 39))

        if self.visible_chars >= len(line):
            draw_next_arrow(screen, 1200, 610, pygame.time.get_ticks())

        draw_text(screen, self.fonts["small"], "Enter / 다음 : 문장 완성 → 다음 대사", (54, 670), MUTED)
        self.skin.draw_button(screen, self.buttons["previous"], "◀ 이전", self.fonts["medium"], mouse)
        self.skin.draw_button(screen, self.buttons["next"], "다음 ▶", self.fonts["medium"], mouse, primary=True)

    def _draw_receipt(self, screen, mouse):
        """1~15주차 전체 기록과 최종 학점을 영수증 형태로 출력한다."""
        screen.fill(DARK)

        # 좌측 상단 배지
        self.skin.draw_panel(screen, (28, 24, 180, 46), radius=12)
        draw_text(screen, self.fonts["medium"], "최종 점수", (118, 45), GOLD, center=True)

        # 영수증 슬라이드 업 애니메이션
        ease = 1.0 - (1.0 - self.print_progress) ** 3
        offset_y = int((1.0 - ease) * 320)
        rect = self.receipt_rect.move(0, offset_y)

        draw_receipt_paper(screen, rect)

        lx = rect.left + 34
        rx = rect.right - 34
        cx = rect.centerx

        # ── 헤더 ──
        y = rect.top + 22
        title_s = self.r_fonts["large"].render("*** 최종 점수 ***", True, INK)
        screen.blit(title_s, title_s.get_rect(center=(cx, y + 12)))

        y += 40
        draw_dashed_line(screen, INK_MUTED, lx, rx, y)

        # 컬럼 제목
        y += 12
        screen.blit(self.r_fonts["tiny"].render("주차 / 에피소드 성적", True, INK_MUTED), (lx, y))
        col_r = self.r_fonts["tiny"].render("호감도", True, INK_MUTED)
        screen.blit(col_r, col_r.get_rect(topright=(rx, y)))

        y += 24
        draw_dashed_line(screen, INK_MUTED, lx, rx, y)

        # ── 1~15주차 항목 출력 ──
        y += 14
        for name, detail, change in self.receipt_items:
            screen.blit(self.r_fonts["medium"].render(name, True, INK), (lx, y))
            screen.blit(self.r_fonts["tiny"].render(f"  └ {detail}", True, INK_MUTED), (lx, y + 23))

            if change is None:
                val_str, val_col = "PASS", INK_MUTED
            else:
                val_str = f"{change:+d}"
                val_col = INK_PLUS if change > 0 else (INK_MINUS if change < 0 else INK_MUTED)

            val_s = self.r_fonts["medium"].render(val_str, True, val_col)
            screen.blit(val_s, val_s.get_rect(topright=(rx, y + 4)))
            y += 48

        # ── 합계 & 최종 학점 ──
        y += 4
        draw_dashed_line(screen, INK, lx, rx, y, dash=10, gap=4, width=2)

        y += 14
        screen.blit(self.r_fonts["total"].render("TOTAL", True, INK), (lx, y))
        total_s = self.r_fonts["total"].render(f"{self.affection} / 100", True, INK)
        screen.blit(total_s, total_s.get_rect(topright=(rx, y)))

        y += 44
        screen.blit(self.r_fonts["large"].render("최종 학점", True, INK), (lx, y))
        grade_s = self.r_fonts["total"].render(self.grade, True, self.ending_color)
        screen.blit(grade_s, grade_s.get_rect(topright=(rx, y - 2)))

        y += 46
        draw_dashed_line(screen, INK_MUTED, lx, rx, y)

        # ── 하단 엔딩 타이틀 ──
        y += 16
        foot_s = self.r_fonts["small"].render(self.ending_title, True, self.ending_color)
        screen.blit(foot_s, foot_s.get_rect(center=(cx, y + 8)))

        # ── 학점 도장 & 우측 하단 '타이틀로 ▶' 버튼 ──
        if self.print_progress >= 1.0:
            stamp_surf = pygame.Surface((116, 44), pygame.SRCALPHA)
            pygame.draw.rect(stamp_surf, self.ending_color, stamp_surf.get_rect(), 3, border_radius=8)
            st_txt = self.r_fonts["medium"].render(f"학점 {self.grade}", True, self.ending_color)
            stamp_surf.blit(st_txt, st_txt.get_rect(center=(58, 22)))
            stamp_surf = pygame.transform.rotate(stamp_surf, -12)
            screen.blit(stamp_surf, stamp_surf.get_rect(center=(rect.right - 76, rect.top + 38)))

            self.skin.draw_button(screen, self.buttons["finish"], "타이틀로  ▶", self.fonts["medium"], mouse, primary=True)
            hint = self.fonts["small"].render("Enter / Space : 타이틀로", True, MUTED)
            screen.blit(hint, hint.get_rect(center=(self.buttons["finish"].centerx, self.buttons["finish"].top - 22)))


# ──────────────────────────────────────────────
# 5. 단독 실행 테스트용
# ──────────────────────────────────────────────
if __name__ == "__main__":
    TEST_AFFECTION = 100  # 5(F) / 45(C+) / 75(B+) / 85(A) / 100(히든) 으로 바꿔 테스트 가능

    class TestState:
        def __init__(self, affection):
            self.professor_affection = affection
            self.completed_events = {
                "week2_late": {"change": -50},
                "week2_reply": {"change": 5, "choice": 0},
                "week4_answer": {"change": 10, "correct": True},
                "week6_run": {"change": 20, "avoided": 18, "row": 1},
                "week8_midterm": {"change": 20, "score": 20, "max_score": 25},
                "week11_cpr": {"change": 10, "score": 87.5, "outcome": "success"},
                "week15_exam": {"change": 20, "score": 100, "correct": 5},
            }

    pygame.init()
    screen = pygame.display.set_mode((SCREEN_W, SCREEN_H), pygame.SCALED)
    pygame.display.set_caption("16주차 단독 테스트 - 최종 점수")
    clock = pygame.time.Clock()

    game = Week16(state=TestState(TEST_AFFECTION))
    running = True
    while running:
        elapsed_ms = clock.tick(FPS)
        for event in pygame.event.get():
            if event.type == pygame.QUIT or (event.type == pygame.KEYDOWN and event.key == pygame.K_ESCAPE):
                running = False
            elif game.handle_event(event) == "complete":
                print(f"[16주차 종료] 학점={game.grade}, 엔딩={game.ending_title}")
                running = False
        game.update(elapsed_ms)
        game.draw(screen)
        pygame.display.flip()

    pygame.quit()