"""
9주차 슬롯: 1~8주차 중간 성적 및 호감도 정산 영수증 (week9.py)
- 메인 연동: main.py가 Week9 클래스를 불러와 실행 (MODE = "game")
- 단독 테스트: python week9.py
"""
import os
import unicodedata
from pathlib import Path
import pygame
from ui_skin import UISkin

MODE = "game"
TITLE = "중간 정산"

# ──────────────────────────────────────────────
# 1. 기본 설정
# ──────────────────────────────────────────────
SCREEN_W, SCREEN_H = 1280, 720
FPS = 60

BASE_DIR = Path(__file__).resolve().parent
SEARCH_DIRS = [
    BASE_DIR / "assets",
    BASE_DIR / "assets" / "6주차_스토리",
    BASE_DIR,
]
CUSTOM_FONT_NAME = "6주차_글씨체.ttf"

# 색상 팔레트
DARK_BG = (23, 29, 49)
GOLD = (241, 209, 157)
CREAM = (251, 248, 241)
MUTED = (174, 184, 204)

PAPER = (248, 244, 232)          # 영수증 종이색
PAPER_SHADOW = (12, 15, 28)
INK = (36, 34, 42)               # 영수증 기본 잉크색
INK_MUTED = (115, 110, 102)      # 영수증 흐린 잉크색
INK_PLUS = (32, 138, 76)         # 호감도 상승 (초록)
INK_MINUS = (204, 58, 58)        # 호감도 하락 (빨강)


# ──────────────────────────────────────────────
# 2. 폰트 및 그리기 도우미
# ──────────────────────────────────────────────
def nfc(text):
    return unicodedata.normalize("NFC", text)


def find_font_file(filename):
    wanted = nfc(filename)
    for folder in SEARCH_DIRS:
        if not folder.is_dir():
            continue
        for f in os.listdir(folder):
            if nfc(f) == wanted:
                return str(folder / f)
    for name in ("malgungothic", "malgun gothic", "nanumgothic", "applegothic"):
        found = pygame.font.match_font(name)
        if found:
            return found
    return None


def draw_dashed_line(surface, color, x1, x2, y, dash=8, gap=5, width=2):
    x = x1
    while x < x2:
        pygame.draw.line(surface, color, (x, y), (min(x + dash, x2), y), width)
        x += dash + gap


def draw_receipt_paper(surface, rect):
    """위아래 톱니 모양이 있는 영수증 종이를 그린다."""
    tooth_w = 14
    tooth_h = 8

    shadow = rect.move(10, 12)
    pygame.draw.rect(surface, PAPER_SHADOW, shadow)
    pygame.draw.rect(surface, PAPER, rect)

    # 위쪽 톱니
    x = rect.left
    while x < rect.right:
        nx = min(x + tooth_w, rect.right)
        mid = (x + nx) // 2
        pygame.draw.polygon(surface, PAPER, [(x, rect.top), (mid, rect.top - tooth_h), (nx, rect.top)])
        x = nx

    # 아래쪽 톱니
    x = rect.left
    while x < rect.right:
        nx = min(x + tooth_w, rect.right)
        mid = (x + nx) // 2
        pygame.draw.polygon(surface, PAPER, [(x, rect.bottom), (mid, rect.bottom + tooth_h), (nx, rect.bottom)])
        x = nx


# ──────────────────────────────────────────────
# 3. 9주차 슬롯: 중간 정산 영수증 클래스
# ──────────────────────────────────────────────
class Week9:
    def __init__(self, state=None, fonts=None, load_image=None):
        self.state = state
        self.base_fonts = fonts or self._default_base_fonts()
        self.skin = UISkin()

        # 6주차_글씨체.ttf 로드 (없으면 시스템 한글 폰트)
        r_font = find_font_file(CUSTOM_FONT_NAME)
        self.r_fonts = {
            "tiny": pygame.font.Font(r_font, 15),
            "small": pygame.font.Font(r_font, 19),
            "medium": pygame.font.Font(r_font, 23),
            "large": pygame.font.Font(r_font, 30),
            "total": pygame.font.Font(r_font, 34),
        }

        self.items = self._build_receipt_items()
        self.total_affection = self.state.professor_affection if self.state else 50
        self.stamp_text, self.stamp_color = self._get_stamp(self.total_affection)

        # 영수증 출력 애니메이션 (0.0 -> 1.0)
        self.print_progress = 0.0
        self.print_speed = 0.0018

        self.receipt_rect = pygame.Rect(360, 92, 560, 535)
        self.next_button = pygame.Rect(970, 625, 270, 58)

    def _default_base_fonts(self):
        path = find_font_file("")
        return {
            "small": pygame.font.Font(path, 21),
            "medium": pygame.font.Font(path, 25),
            "body": pygame.font.Font(path, 31),
            "large": pygame.font.Font(path, 40),
            "hud": pygame.font.Font(path, 15),
        }
#====================================직접 작성 시작 부분==========================================================================
    def _build_receipt_items(self):
        """ScoreState.completed_events에서 1~8주차 기록을 읽어 영수증 항목으로 정리한다."""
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

        # 6주차 이공관 달리기
        w6 = events.get("week6_run") or events.get("week6_score")
        if isinstance(w6, dict):
            avoided = w6.get("avoided")
            row = w6.get("row")
            if avoided is not None and row is not None:
                w6_detail = f"피함 {avoided}/20 · {row}번째 줄"
            else:
                w6_detail = "이공관 도착 완료"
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

        return items

    def _get_stamp(self, affection):
        if affection >= 40:
            return "A+ 유력!", INK_PLUS
        elif affection >= 28:
            return "순항 중", (45, 110, 195)
        elif affection >= 14:
            return "분발 필요", (210, 125, 30)
        return "F 위기!", INK_MINUS
#===================직접 작석 끝 부분=========================================================================


    # ──────────────────────────────────────────────
    # 4. main.py 연동 메서드
    # ──────────────────────────────────────────────
    def handle_event(self, event):
        if event.type == pygame.KEYDOWN and event.key in (pygame.K_RETURN, pygame.K_SPACE, pygame.K_RIGHT):
            if self.print_progress < 1.0:
                self.print_progress = 1.0
                return None
            return "complete"

        if event.type == pygame.MOUSEBUTTONDOWN and event.button == 1:
            if self.print_progress < 1.0:
                self.print_progress = 1.0
                return None
            if self.next_button.collidepoint(event.pos):
                return "complete"

        return None

    def update(self, elapsed_ms):
        if self.print_progress < 1.0:
            self.print_progress = min(1.0, self.print_progress + elapsed_ms * self.print_speed)

    def draw(self, screen):
        mouse = pygame.mouse.get_pos()
        screen.fill(DARK_BG)

        # 좌측 상단 배지
        self.skin.draw_panel(screen, (28, 24, 180, 46), radius=12)
        badge = self.base_fonts["medium"].render("중간 정산", True, GOLD)
        screen.blit(badge, badge.get_rect(center=(118, 45)))

        # 영수증 슬라이드 업 효과
        ease = 1.0 - (1.0 - self.print_progress) ** 3
        offset_y = int((1.0 - ease) * 320)
        rect = self.receipt_rect.move(0, offset_y)

        draw_receipt_paper(screen, rect)

        lx = rect.left + 34
        rx = rect.right - 34
        cx = rect.centerx

        # ── 영수증 상단 헤더 ──
        y = rect.top + 26
        title_s = self.r_fonts["large"].render("*** 중간 정산 ***", True, INK)
        screen.blit(title_s, title_s.get_rect(center=(cx, y + 14)))

        y += 46
        draw_dashed_line(screen, INK_MUTED, lx, rx, y)

        # 컬럼 제목
        y += 14
        screen.blit(self.r_fonts["tiny"].render("주차 / 에피소드 성적", True, INK_MUTED), (lx, y))
        col_r = self.r_fonts["tiny"].render("호감도", True, INK_MUTED)
        screen.blit(col_r, col_r.get_rect(topright=(rx, y)))

        y += 26
        draw_dashed_line(screen, INK_MUTED, lx, rx, y)

        # ── 주차별 항목 출력 ──
        y += 18
        for name, detail, change in self.items:
            screen.blit(self.r_fonts["medium"].render(name, True, INK), (lx, y))
            screen.blit(self.r_fonts["tiny"].render(f"  └ {detail}", True, INK_MUTED), (lx, y + 27))

            if change is None:
                val_str, val_col = "PASS", INK_MUTED
            else:
                val_str = f"{change:+d}"
                val_col = INK_PLUS if change > 0 else (INK_MINUS if change < 0 else INK_MUTED)

            val_s = self.r_fonts["medium"].render(val_str, True, val_col)
            screen.blit(val_s, val_s.get_rect(topright=(rx, y + 6)))
            y += 56

        # ── 합계 영역 ──
        y += 6
        draw_dashed_line(screen, INK, lx, rx, y, dash=10, gap=4, width=2)

        y += 18
        screen.blit(self.r_fonts["total"].render("TOTAL", True, INK), (lx, y))
        total_s = self.r_fonts["total"].render(f"{self.total_affection} / 100", True, INK)
        screen.blit(total_s, total_s.get_rect(topright=(rx, y)))

        y += 50
        draw_dashed_line(screen, INK_MUTED, lx, rx, y)

        # ── 하단 응원 문구 ──
        y += 20
        foot_s = self.r_fonts["tiny"].render("남은 후반부 학기도 A+를 향해 화이팅!", True, INK_MUTED)
        screen.blit(foot_s, foot_s.get_rect(center=(cx, y + 6)))

        # ── 평가 도장 & 다음 버튼 (영수증 출력 완료 후 표시) ──
        if self.print_progress >= 1.0:
            stamp_surf = pygame.Surface((132, 46), pygame.SRCALPHA)
            pygame.draw.rect(stamp_surf, self.stamp_color, stamp_surf.get_rect(), 3, border_radius=8)
            st_txt = self.r_fonts["small"].render(self.stamp_text, True, self.stamp_color)
            stamp_surf.blit(st_txt, st_txt.get_rect(center=(66, 23)))
            stamp_surf = pygame.transform.rotate(stamp_surf, -12)
            screen.blit(stamp_surf, stamp_surf.get_rect(center=(rect.right - 84, rect.top + 42)))

            self.skin.draw_button(screen, self.next_button, "다음 이야기로  ▶", self.base_fonts["medium"], mouse, primary=True)
            hint = self.base_fonts["small"].render("Enter / Space : 계속", True, MUTED)
            screen.blit(hint, hint.get_rect(center=(self.next_button.centerx, self.next_button.top - 22)))


# ──────────────────────────────────────────────
# 5. 단독 실행 테스트용
# ──────────────────────────────────────────────
if __name__ == "__main__":
    class TestState:
        def __init__(self):
            self.professor_affection = 55
            self.completed_events = {
                "week2_late": {"change": -50},
                "week2_reply": {"change": 5, "choice": 0},
                "week4_answer": {"change": 10, "correct": True},
                "week6_run": {"change": 20, "avoided": 18, "row": 1},
                "week8_midterm": {"change": 20, "score": 20, "max_score": 25},
            }

    pygame.init()
    screen = pygame.display.set_mode((SCREEN_W, SCREEN_H), pygame.SCALED)
    pygame.display.set_caption("9주차 단독 테스트 - 중간 정산")
    clock = pygame.time.Clock()

    game = Week9(state=TestState())
    running = True
    while running:
        elapsed_ms = clock.tick(FPS)
        for event in pygame.event.get():
            if event.type == pygame.QUIT or (event.type == pygame.KEYDOWN and event.key == pygame.K_ESCAPE):
                running = False
            elif game.handle_event(event) == "complete":
                print("[중간 정산 확인 완료]")
                running = False
        game.update(elapsed_ms)
        game.draw(screen)
        pygame.display.flip()

    pygame.quit()