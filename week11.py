"""
11주차 에피소드: 심폐소생술(CPR) 리듬게임 모듈 (week11.py)
- 메인 연동: main.py에서 자동으로 Week11 클래스를 불러와 실행
- 단독 테스트: python week11.py
"""

from pathlib import Path
import os
import pygame
from ui_skin import UISkin, draw_text_outlined, draw_next_arrow

MODE = "game"
TITLE = "심폐소생술 리듬 챌린지"

# ──────────────────────────────────────────────
# 1. 기본 화면 / 색상 설정
# ──────────────────────────────────────────────
ROOT = Path(__file__).resolve().parent
ASSETS = ROOT / "assets"

W, H = 1280, 720
ART_H = 470
GRID_Y = 545
FPS = 60
TYPE_INTERVAL_MS = 45

DARK = (23, 29, 49)
GOLD = (241, 209, 157)
CREAM = (251, 248, 241)
MUTED = (174, 184, 204)

COLOR_PERFECT = (72, 235, 115)
COLOR_GOOD = (130, 225, 110)
COLOR_BAD = (255, 120, 90)
COLOR_MISS = (235, 65, 65)

CELL_BG_IDLE = (18, 20, 28)
CELL_BG_GREEN = (32, 115, 58)
CELL_BG_RED = (145, 38, 42)

# ──────────────────────────────────────────────
# 2. 타이밍 & 음악 설정
# ──────────────────────────────────────────────

#================================================직접 작성 시작 부분===============================================
BGM_CANDIDATES = ["cpr_bgm.mp3", "cpr_bgm.ogg", "cpr_bgm.wav"]
GLOBAL_OFFSET_MS = 0

JUDGE_WINDOWS = {
    "PERFECT": 90,
    "GOOD": 165,
    "BAD": 240,
}

JUDGE_SCORES = {
    "PERFECT": 2.5,
    "GOOD": 1.5,
    "BAD": 0.5,
    "MISS": 0.0,
}

STAGE_TIMINGS = [
    {
        "name": "1단계 · 심폐소생술의 기초",
        "pattern": ["Q", "Q", "Q", "Q", "W", "W", "W", "W"],
        "preview_start_ms": 3000,
        "preview_beat_ms": 328,
        "input_start_ms": 5700,
        "input_beat_ms": 328,
    },
    {
        "name": "2단계 · 밀당의 고수",
        "pattern": ["Q", "W", "Q", "W", "Q", "W", "Q", "W"],
        "preview_start_ms": 8200,
        "preview_beat_ms": 328,
        "input_start_ms": 11000,
        "input_beat_ms": 328,
    },
    {
        "name": "3단계 · 엇박자 응급처치",
        "pattern": ["Q", "Q", "W", "W", "Q", "Q", "W", "W"],
        "preview_start_ms": 13600,
        "preview_beat_ms": 328,
        "input_start_ms": 16200,
        "input_beat_ms": 328,
    },
    {
        "name": "4단계 · 과호흡 주의",
        "pattern": ["Q", "Q", "Q", "W", "W", "W", "W", "Q"],
        "preview_start_ms": 19100,
        "preview_beat_ms": 328,
        "input_start_ms": 21700,
        "input_beat_ms": 328,
    },
    {
        "name": "5단계 · 알파메일의 부활",
        "pattern": ["Q", "W", "W", "Q", "W", "Q", "Q", "W"],
        "preview_start_ms": 24400,
        "preview_beat_ms": 328,
        "input_start_ms": 27000,
        "input_beat_ms": 328,
    },
]

# ──────────────────────────────────────────────
# 3. 11주차 스토리 대본 데이터
# ──────────────────────────────────────────────
INTRO_SCENES = [
    {
        "title": "평화로운 11주차 강의",
        "image": "w11_intro_01.png",
        "talk": [
            ("내레이션", "어느덧 학기도 후반부, 평화로운 11주차 파이썬 응용 수업 시간."),
            ("최웅 교수님", "자, 여러분. 이렇게 무한 루프에 빠지면 프로그램이 멈추죠? 반드시 탈출 조건을 넣어줘야 합니다."),
            ("나", "(오늘도 교수님 목소리는 꿀이 흐르네... 코드가 머리에 쏙쏙 들어와!)"),
            ("학생 A", "역시 웅교수님... 강의력까지 완벽하시다..."),
        ],
    },
    {
        "title": "갑작스러운 시스템 오류",
        "image": "w11_intro_02.png",
        "talk": [
            ("최웅 교수님", "그래서 여기서 가장 중요한 건... 윽?!"),
            ("나", "어? 교수님?! 갑자기 왜 그러세요?!"),
            ("최웅 교수님", "미안하네... 내 심장에... Fatal Error가... 발생한 것 같군..."),
            ("내레이션", "그 말을 끝으로, 최웅 교수님이 강단 바닥으로 힘없이 쓰러지셨다!"),
        ],
    },
    {
        "title": "아수라장이 된 강의실",
        "image": "w11_intro_03.png",
        "talk": [
            ("학생 A", "꺄악! 교수님이 쓰러지셨어!!"),
            ("학생 B", "빨리 119 불러!! 아니, 숨을 안 쉬시잖아?!"),
            ("친구", "큰일 났다! 구급차 올 때까지 기다리면 늦어! 심폐소생술 할 줄 아는 사람?!"),
            ("내레이션", "다급한 외침이 울려 퍼졌지만, 당황한 강의실은 순식간에 얼어붙었다."),
        ],
    },
    {
        "title": "A+는 내가 지킨다",
        "image": "w11_intro_04.png",
        "talk": [
            ("나", "비켜! 내가 할게!!"),
            ("친구", "야, 너 심폐소생술 해 본 적 있어?!"),
            ("나", "걱정 마! 유튜브 쇼츠로 리듬까지 완벽하게 마스터했어! 무엇보다 내 이번 학기 A+를 이대로 잃을 순 없지!"),
            ("내레이션", "나는 망설임 없이 강단으로 달려가 쓰러진 교수님 옆에 무릎을 꿇었다."),
        ],
    },
    {
        "title": "운명의 리듬, 심폐소생술!",
        "image": "w11_intro_05.png",
        "talk": [
            ("나", "교수님, 정신 차리세요! 제가 지금 바로 강제 재부팅해 드릴게요!"),
            ("내레이션", "심폐소생술의 생명은 정확한 박자. 흉부압박(Q)과 인공호흡(W)의 완벽한 리듬이 필요하다."),
            ("나", "(잠깐... 인공호흡이면... 교수님이랑...?! 아니야, 지금은 살리는 게 먼저야!!)"),
            ("내레이션", "자, 박자에 맞춰 최웅 교수님의 심장을 다시 뛰게 하자!"),
        ],
    },
]

ENDING_SCENES = {
    "success": [
        {
            "title": "기적의 재부팅",
            "image": "w11_end_success.png",
            "talk": [
                ("최웅 교수님", "읍... 푸하!! ...방금 그 완벽한 리듬은 뭐였지? 내 심장이 아주 쾌적하게 재부팅됐군!"),
                ("나", "교수님!! 정신이 드셨어요?! 다행이다... 진짜 큰일 나는 줄 알았어요!"),
                ("최웅 교수님", "자네의 정확한 응급처치 덕분에 치명적인 오류를 넘겼네. 이 은혜는 절대 잊지 않겠어. 정말 고맙네!"),
                ("내레이션", "교수님의 따뜻한 눈빛이 나를 향했다. 강의실에는 학생들의 우레와 같은 박수가 터져 나왔다. [호감도 +20]"),
            ],
        },
    ],
    "amnesia": [
        {
            "title": "공장 초기화",
            "image": "w11_end_amnesia.png",
            "talk": [
                ("최웅 교수님", "으으... 여기가 어디지...? ...그나저나 학생, 혹시 나랑 아는 사이인가?"),
                ("나", "네?! 교수님, 저잖아요! 매주 수업 듣고 질문도 열심히 하던...!"),
                ("최웅 교수님", "글쎄... 자네에 대한 데이터가 내 메모리에서 싹 날아간 것 같군. 완전히 '초기화'됐어."),
                ("내레이션", "목숨은 건지셨지만, 엉망진창인 박자의 충격으로 나에 대한 기억만 깔끔하게 포맷되어 버렸다... 그래도 교수님을 구한 공은 남았다. [호감도 +10]"),
            ],
        },
    ],
    "gameover": [
        {
            "title": "긴급 이송",
            "image": "w11_end_bad_01.png",
            "talk": [
                ("학생 A", "구급차 왔다! 다들 빨리 비켜!!"),
                ("내레이션", "엇박자의 향연 끝에 결국 교수님은 깨어나지 못하셨고, 그대로 응급실로 실려 가셨다."),
                ("친구", "야... 너 방금 심폐소생술을 한 거야, 교수님 명치를 때린 거야...?"),
                ("나", "아, 아니야... 내 손가락이 분명 박자를 맞췄는데..."),
            ],
        },
        {
            "title": "[BAD ENDING] 사라진 파이썬 응용",
            "image": "w11_end_bad_02.png",
            "talk": [
                ("내레이션", "며칠 뒤, 학교 포털에 청천벽력 같은 공지가 올라왔다."),
                ("내레이션", "\"담당 교수의 장기 휴양으로 인해 이번 학기 '파이썬 응용' 강의는 폐강 처리됩니다.\""),
                ("나", "안 돼... 내 학점... 내 A+... 그리고 내 웅교수님...!!"),
                ("내레이션", "그렇게 나의 이번 학기와 로맨스는 흔적도 없이 삭제되었다. [GAME OVER]"),
            ],
        },
    ],
}
#=============================================================직접 작성 끝부분 =================================================================

# ──────────────────────────────────────────────
# 4. 그리기 도우미 함수
# ──────────────────────────────────────────────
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


def draw_heart_icon(surface, cx, cy, size=18):
    pink = (255, 105, 155)
    dark = (40, 15, 25)
    r = size // 2
    pygame.draw.circle(surface, dark, (cx - r // 2, cy - r // 3), r // 2 + 2)
    pygame.draw.circle(surface, dark, (cx + r // 2, cy - r // 3), r // 2 + 2)
    pygame.draw.polygon(surface, dark, [
        (cx - r - 2, cy - r // 4), (cx + r + 2, cy - r // 4), (cx, cy + r + 3),
    ])
    pygame.draw.circle(surface, pink, (cx - r // 2, cy - r // 3), r // 2)
    pygame.draw.circle(surface, pink, (cx + r // 2, cy - r // 3), r // 2)
    pygame.draw.polygon(surface, pink, [
        (cx - r, cy - r // 4), (cx + r, cy - r // 4), (cx, cy + r),
    ])


def draw_lips_icon(surface, cx, cy, size=22):
    red = (225, 38, 52)
    highlight = (255, 120, 130)
    dark = (45, 10, 15)
    w, h = size, int(size * 0.65)
    upper = [
        (cx - w, cy), (cx - w // 2, cy - h), (cx, cy - h // 3),
        (cx + w // 2, cy - h), (cx + w, cy), (cx, cy + 2),
    ]
    lower = [
        (cx - w, cy), (cx, cy + 2), (cx + w, cy),
        (cx + w // 2, cy + h), (cx - w // 2, cy + h),
    ]
    pygame.draw.polygon(surface, red, upper)
    pygame.draw.polygon(surface, red, lower)
    pygame.draw.polygon(surface, dark, upper, 2)
    pygame.draw.polygon(surface, dark, lower, 2)
    pygame.draw.line(surface, dark, (cx - w + 3, cy), (cx + w - 3, cy), 2)
    pygame.draw.line(surface, highlight, (cx - w // 3, cy + h // 2), (cx + w // 3, cy + h // 2), 2)


# ──────────────────────────────────────────────
# 5. 11주차 게임 본체 클래스
# ──────────────────────────────────────────────
class Week11:
    def __init__(self, state, fonts, load_image=None):
        self.state = state
        self.fonts = fonts
        self.skin = UISkin()

        font_path = self._guess_font_path()
        self.big_font = pygame.font.Font(font_path, 58)
        self.key_font = pygame.font.Font(font_path, 48)

        self.story_images = {}
        self.cpr_sprites = {
            "idle": self._load_optional_image("cpr_idle.png", (W, GRID_Y)),
            "press": self._load_optional_image("cpr_press.png", (W, GRID_Y)),
            "breath": self._load_optional_image("cpr_breath.png", (W, GRID_Y)),
        }
        self.bgm_path = self._find_bgm()

        self.buttons = {
            "previous": pygame.Rect(899, 653, 150, 51),
            "next": pygame.Rect(1060, 653, 174, 51),
            "start_game": pygame.Rect(470, 585, 340, 68),
            "retry_game": pygame.Rect(295, 595, 320, 66),
            "to_ending": pygame.Rect(665, 595, 320, 66),
            "retry_choice": pygame.Rect(330, 420, 290, 66),   # 폐강 엔딩 후: 다시 도전하기
            "quit_choice": pygame.Rect(660, 420, 290, 66),    # 폐강 엔딩 후: 여기서 마치기
        }

        self.last_result = {
            "outcome": None,
            "score": 0.0,
            "affection_delta": 0,
        }
        self.debug_sync = False
        self.reset()

    def _guess_font_path(self):
        for name in ("malgungothic", "malgun gothic", "nanumgothic", "notosanscjkkr", "applegothic"):
            f = pygame.font.match_font(name)
            if f:
                return f
        if os.name == "nt":
            path = Path(os.environ.get("WINDIR", "C:/Windows")) / "Fonts" / "malgun.ttf"
            if path.exists():
                return str(path)
        return None

    def _load_optional_image(self, filename, size):
        path = ASSETS / filename
        if path.is_file():
            img = pygame.image.load(str(path)).convert_alpha()
            return pygame.transform.smoothscale(img, size)
        return None

    def _find_bgm(self):
        for name in BGM_CANDIDATES:
            path = ASSETS / name
            if path.is_file():
                return path
        return None

    def _get_story_image(self, filename):
        if filename not in self.story_images:
            self.story_images[filename] = self._load_optional_image(filename, (W, ART_H))
        return self.story_images[filename]

    # ── 초기화 ──
    def reset(self):
        self._stop_bgm()
        self.phase = "intro_story"  # intro_story -> ready -> playing -> result -> ending_story
        self.current_scenes = INTRO_SCENES
        self.scene_index = 0
        self.dialogue_index = 0
        self.visible_chars = 0
        self.type_elapsed_ms = 0
        self._reset_rhythm_state()

    def _reset_rhythm_state(self):
        self.stage_index = 0
        self.stages = self._build_stage_runtime_data()
        self.song_time_ms = 0.0
        self.bgm_started = False
        self.stage_finish_wait_ms = 0.0
        self.rhythm_score = 0.0
        self.counts = {"PERFECT": 0, "GOOD": 0, "BAD": 0, "MISS": 0}
        self.last_judge_text = ""
        self.last_judge_color = COLOR_PERFECT
        self.judge_timer_ms = 0
        self.pose = "idle"
        self.pose_timer_ms = 0

    def _build_stage_runtime_data(self):
        runtime_stages = []
        for cfg in STAGE_TIMINGS:
            preview_ms = list(cfg["custom_preview_ms"]) if "custom_preview_ms" in cfg else [
                cfg["preview_start_ms"] + i * cfg["preview_beat_ms"] for i in range(8)
            ]
            input_ms = list(cfg["custom_input_ms"]) if "custom_input_ms" in cfg else [
                cfg["input_start_ms"] + i * cfg["input_beat_ms"] for i in range(8)
            ]
            runtime_stages.append({
                "name": cfg["name"],
                "pattern": list(cfg["pattern"]),
                "preview_ms": preview_ms,
                "input_ms": input_ms,
                "judgments": [None] * 8,
            })
        return runtime_stages

    # ── 음악 제어 ──
    def _start_bgm(self):
        self.song_time_ms = 0.0
        self.bgm_started = False
        if self.bgm_path and pygame.mixer.get_init():
            try:
                pygame.mixer.music.load(str(self.bgm_path))
                pygame.mixer.music.play()
                self.bgm_started = True
            except pygame.error:
                self.bgm_started = False

    def _stop_bgm(self):
        if pygame.mixer.get_init():
            pygame.mixer.music.stop()
        self.bgm_started = False

    # ── 스토리 제어 ──
    def _current_line(self):
        return self.current_scenes[self.scene_index]["talk"][self.dialogue_index][1]

    def _restart_typing(self):
        self.visible_chars = 0
        self.type_elapsed_ms = 0

    def _story_next(self):
        if self.visible_chars < len(self._current_line()):
            self.visible_chars = len(self._current_line())
            self.type_elapsed_ms = 0
            return None

        talk_count = len(self.current_scenes[self.scene_index]["talk"])
        if self.dialogue_index + 1 < talk_count:
            self.dialogue_index += 1
            self._restart_typing()
        elif self.scene_index + 1 < len(self.current_scenes):
            self.scene_index += 1
            self.dialogue_index = 0
            self._restart_typing()
        else:
            if self.phase == "intro_story":
                self.phase = "ready"
            elif self.phase == "ending_story":
                if self.last_result["outcome"] == "gameover":
                    self.phase = "gameover_choice"   # 다시 도전 / 여기서 마치기 선택 화면
                    return None
                return "complete"
        return None

    def _quit_here(self):
        """'여기서 마치기': 폐강 결과(호감도 +0)를 기록하고 main.py에 게임 종료를 알린다."""
        if self.state is not None:
            self.state.apply_affection(
                "week11_cpr",
                0,
                outcome="gameover",
                score=self.last_result["score"],
            )
        self._stop_bgm()
        return "gameover"

    def _story_prev(self):
        if self.dialogue_index > 0:
            self.dialogue_index -= 1
            self._restart_typing()
        elif self.scene_index > 0:
            self.scene_index -= 1
            self.dialogue_index = len(self.current_scenes[self.scene_index]["talk"]) - 1
            self._restart_typing()

    # ── 리듬게임 판정 로직 ──
    def _begin_rhythm_game(self):
        self._reset_rhythm_state()
        self.phase = "playing"
        # 한글 입력 상태(IME)에서는 Mac이 Q/W 키를 한글 조합(ㅂ/ㅈ)에 써버려서 게임에 키가 안 들어온다.
        # 리듬게임 중에는 글자 입력 모드를 꺼서, 한/영 상태와 상관없이 Q/W가 바로 들어오게 한다.
        pygame.key.stop_text_input()
        self._start_bgm()

    def _apply_judge(self, stage, idx, judge):
        stage["judgments"][idx] = judge
        self.counts[judge] += 1
        self.rhythm_score += JUDGE_SCORES[judge]

        text_map = {
            "PERFECT": ("PERFECT!", COLOR_PERFECT),
            "GOOD": ("GOOD!", COLOR_GOOD),
            "BAD": ("BAD", COLOR_BAD),
            "MISS": ("MISS", COLOR_MISS),
        }
        self.last_judge_text, self.last_judge_color = text_map[judge]
        self.judge_timer_ms = 550

    def _handle_rhythm_key(self, pressed_key):
        self.pose = "press" if pressed_key == "Q" else "breath"
        self.pose_timer_ms = 220

        if self.debug_sync:
            print(f"[SYNC DEBUG] key={pressed_key} | time={int(self.song_time_ms)} ms")

        stage = self.stages[self.stage_index]
        bad_win = JUDGE_WINDOWS["BAD"]

        best_idx = None
        best_diff = None
        for i in range(8):
            if stage["judgments"][i] is not None:
                continue
            diff = abs(self.song_time_ms - stage["input_ms"][i])
            if diff <= bad_win and (best_diff is None or diff < best_diff):
                best_idx = i
                best_diff = diff

        if best_idx is None:
            return

        if pressed_key != stage["pattern"][best_idx]:
            self._apply_judge(stage, best_idx, "MISS")
            return

        if best_diff <= JUDGE_WINDOWS["PERFECT"]:
            self._apply_judge(stage, best_idx, "PERFECT")
        elif best_diff <= JUDGE_WINDOWS["GOOD"]:
            self._apply_judge(stage, best_idx, "GOOD")
        else:
            self._apply_judge(stage, best_idx, "BAD")

    def _finish_rhythm_game(self):
        self._stop_bgm()
        pygame.key.start_text_input()   # 리듬게임이 끝나면 글자 입력 모드 원래대로
        final_score = round(self.rhythm_score, 1)

        if final_score >= 60.0:
            outcome, delta = "success", 20
        elif final_score >= 20.0:
            outcome, delta = "amnesia", 10
        else:
            outcome, delta = "gameover", 0

        self.last_result = {
            "outcome": outcome,
            "score": final_score,
            "affection_delta": delta,
        }
        self.phase = "result"

    def _enter_ending_story(self):
        outcome = self.last_result["outcome"]
        delta = self.last_result["affection_delta"]

        # ScoreState에 호감도 반영 (재도전 후 확정할 때 한 번만 저장)
        if self.state is not None and outcome != "gameover":
            self.state.apply_affection(
                "week11_cpr",
                delta,
                outcome=outcome,
                score=self.last_result["score"],
            )

        self.current_scenes = ENDING_SCENES[outcome]
        self.scene_index = 0
        self.dialogue_index = 0
        self._restart_typing()
        self.phase = "ending_story"

    # ──────────────────────────────────────────────
    # 6. 메인 루프 연동 메서드
    # ──────────────────────────────────────────────
    def handle_event(self, event):
        if event.type == pygame.KEYDOWN and event.key == pygame.K_F1:
            self.debug_sync = not self.debug_sync
            print(f"[SYNC DEBUG] {'ON' if self.debug_sync else 'OFF'}")
            return None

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

        elif self.phase == "ready":
            if event.type == pygame.KEYDOWN and event.key in (pygame.K_RETURN, pygame.K_SPACE):
                self._begin_rhythm_game()
            elif event.type == pygame.MOUSEBUTTONDOWN and event.button == 1:
                if self.buttons["start_game"].collidepoint(event.pos):
                    self._begin_rhythm_game()

        elif self.phase == "playing":
            if event.type == pygame.KEYDOWN:
                # key(글자) 또는 scancode(키보드의 물리적 위치) 둘 중 하나만 맞아도 인식
                if event.key == pygame.K_q or event.scancode == pygame.KSCAN_Q:
                    self._handle_rhythm_key("Q")
                elif event.key == pygame.K_w or event.scancode == pygame.KSCAN_W:
                    self._handle_rhythm_key("W")
                elif event.key == pygame.K_SPACE and self.debug_sync:
                    print(f"[SYNC DEBUG] MARK | time={int(self.song_time_ms)} ms")

        elif self.phase == "gameover_choice":
            if event.type == pygame.KEYDOWN and event.key in (pygame.K_RETURN, pygame.K_SPACE):
                self.phase = "ready"                 # 다시 도전 → 심폐소생술 시작 화면으로
            elif event.type == pygame.MOUSEBUTTONDOWN and event.button == 1:
                if self.buttons["retry_choice"].collidepoint(event.pos):
                    self.phase = "ready"
                elif self.buttons["quit_choice"].collidepoint(event.pos):
                    return self._quit_here()

        elif self.phase == "result":
            if event.type == pygame.KEYDOWN:
                if event.key in (pygame.K_RETURN, pygame.K_SPACE):
                    self._enter_ending_story()
                elif event.key == pygame.K_r:
                    self._begin_rhythm_game()
            elif event.type == pygame.MOUSEBUTTONDOWN and event.button == 1:
                if self.buttons["retry_game"].collidepoint(event.pos):
                    self._begin_rhythm_game()
                elif self.buttons["to_ending"].collidepoint(event.pos):
                    self._enter_ending_story()

        return None

    def update(self, elapsed_ms):
        if self.phase in ("intro_story", "ending_story"):
            total = len(self._current_line())
            if self.visible_chars < total:
                self.type_elapsed_ms += elapsed_ms
                added = self.type_elapsed_ms // TYPE_INTERVAL_MS
                if added:
                    self.visible_chars = min(total, self.visible_chars + added)
                    self.type_elapsed_ms %= TYPE_INTERVAL_MS
            return

        if self.phase != "playing":
            return

        if self.bgm_started and pygame.mixer.get_init() and pygame.mixer.music.get_busy():
            pos = pygame.mixer.music.get_pos()
            self.song_time_ms = pos + GLOBAL_OFFSET_MS if pos >= 0 else self.song_time_ms + elapsed_ms
        else:
            self.song_time_ms += elapsed_ms

        if self.judge_timer_ms > 0:
            self.judge_timer_ms = max(0, self.judge_timer_ms - elapsed_ms)
        if self.pose_timer_ms > 0:
            self.pose_timer_ms = max(0, self.pose_timer_ms - elapsed_ms)
            if self.pose_timer_ms == 0:
                self.pose = "idle"

        stage = self.stages[self.stage_index]
        bad_win = JUDGE_WINDOWS["BAD"]
        for i in range(8):
            if stage["judgments"][i] is None and self.song_time_ms > stage["input_ms"][i] + bad_win:
                self._apply_judge(stage, i, "MISS")

        if all(j is not None for j in stage["judgments"]):
            if self.stage_index + 1 < len(self.stages):
                next_preview = self.stages[self.stage_index + 1]["preview_ms"][0]
                if self.song_time_ms >= next_preview - 350:
                    self.stage_index += 1
            else:
                self.stage_finish_wait_ms += elapsed_ms
                if self.stage_finish_wait_ms >= 1000:
                    self._finish_rhythm_game()

    # ──────────────────────────────────────────────
    # 7. 화면 그리기 (UISkin 통일)
    # ──────────────────────────────────────────────
    def draw(self, screen):
        mouse = pygame.mouse.get_pos()
        if self.phase in ("intro_story", "ending_story"):
            self._draw_story(screen, mouse)
        elif self.phase == "ready":
            self._draw_ready(screen, mouse)
        elif self.phase == "playing":
            self._draw_rhythm(screen)
        elif self.phase == "result":
            self._draw_result(screen, mouse)
        elif self.phase == "gameover_choice":
            self._draw_gameover_choice(screen, mouse)

    def _draw_gameover_choice(self, screen, mouse):
        """폐강 엔딩 뒤: 다시 도전하시겠습니까? / 여기서 마치기"""
        screen.fill(DARK)
        img = self._get_story_image(ENDING_SCENES["gameover"][-1]["image"])
        if img:
            screen.blit(img, (0, 0))
        overlay = pygame.Surface((W, H), pygame.SRCALPHA)
        overlay.fill((12, 16, 28, 200))
        screen.blit(overlay, (0, 0))

        self.skin.draw_panel(screen, (290, 190, 700, 330))
        draw_text_outlined(screen, self.fonts["large"], "다시 도전하시겠습니까?", (W // 2, 262), GOLD, center=True)
        draw_text(screen, self.fonts["small"], "다시 도전하면 심폐소생술 게임으로 돌아가요.", (W // 2, 330), CREAM, center=True)
        draw_text(screen, self.fonts["small"], "여기서 마치면 지금까지의 점수로 게임이 끝나요.", (W // 2, 365), MUTED, center=True)

        self._draw_button(screen, "retry_choice", "다시 도전하기", mouse, primary=True)
        self._draw_button(screen, "quit_choice", "여기서 마치기", mouse)

    def _draw_button(self, screen, key, title, mouse, primary=False):
        self.skin.draw_button(screen, self.buttons[key], title, self.fonts["medium"], mouse, primary)

    def _draw_story(self, screen, mouse):
        scene = self.current_scenes[self.scene_index]
        speaker, line = scene["talk"][self.dialogue_index]

        img = self._get_story_image(scene["image"])
        if img:
            screen.blit(img, (0, 0))
        else:
            pygame.draw.rect(screen, (42, 50, 76), (0, 0, W, ART_H))
            draw_text_outlined(screen, self.fonts["large"], scene["title"], (W // 2, ART_H // 2 - 15), GOLD, center=True)
            draw_text(screen, self.fonts["small"], f"(assets/{scene['image']} 이미지를 넣으면 표시됩니다)", (W // 2, ART_H // 2 + 35), MUTED, center=True)

        # 좌측 상단: 11주차 배지 (우측 상단은 main.py 호감도 HUD 자리로 비워둠)
        self.skin.draw_panel(screen, (28, 24, 135, 46), radius=12)
        draw_text(screen, self.fonts["medium"], "11주차", (95, 45), GOLD, center=True)

        # 하단 대화창
        pygame.draw.rect(screen, DARK, (0, ART_H, W, H - ART_H))
        pygame.draw.line(screen, GOLD, (0, ART_H), (W, ART_H), 3)

        self.skin.draw_panel(screen, (44, 495, 1192, 144))
        tag = self.skin.nameplate(speaker, self.fonts["medium"])
        screen.blit(tag, (65, 495 - tag.get_height() // 2))
        draw_text(screen, self.fonts["small"], f"대사 {self.dialogue_index + 1}/{len(scene['talk'])}", (1100, 518), MUTED)

        for idx, wrapped in enumerate(wrap_text(line[:self.visible_chars], self.fonts["body"], 1100)):
            draw_text_outlined(screen, self.fonts["body"], wrapped, (69, 530 + idx * 39))

        if self.visible_chars >= len(line):
            draw_next_arrow(screen, 1200, 610, pygame.time.get_ticks())

        draw_text(screen, self.fonts["small"], "Enter / 다음 : 문장 완성 → 다음 대사", (54, 670), MUTED)
        self._draw_button(screen, "previous", "◀ 이전", mouse)
        self._draw_button(screen, "next", "다음 ▶", mouse, primary=True)

    def _draw_ready(self, screen, mouse):
        self._draw_cpr_scene_area(screen)
        overlay = pygame.Surface((W, H), pygame.SRCALPHA)
        overlay.fill((12, 16, 28, 195))
        screen.blit(overlay, (0, 0))

        self.skin.draw_panel(screen, (200, 95, 880, 455))
        draw_text_outlined(screen, self.fonts["large"], "11주차 미니게임 · 심폐소생술 리듬 챌린지", (W // 2, 155), GOLD, center=True)

        rules = [
            "1. 총 5단계, 단계마다 8칸의 패턴이 박자에 맞춰 하나씩 나타납니다.",
            "2. 패턴이 다 나온 뒤, 초록 화살표(▼) 타이밍에 맞춰 키를 누르세요!",
            "   • Q 키 : 흉부압박 (하트)     • W 키 : 인공호흡 (입술)",
            "3. PERFECT(2.5점) / GOOD(1.5점) → 초록   |   BAD(0.5점) / MISS(0점) → 빨강",
            "4. 60점 이상: 회복(+20)  /  20~59점: 기억상실(+10)  /  20점 미만: 폐강 엔딩(+0)",
        ]
        for i, line in enumerate(rules):
            color = GOLD if i == 2 else CREAM
            draw_text(screen, self.fonts["medium"], line, (245, 235 + i * 54), color)

        self._draw_button(screen, "start_game", "심폐소생술 시작! (Space)", mouse, primary=True)

    def _draw_cpr_scene_area(self, screen):
        sprite = self.cpr_sprites.get(self.pose) or self.cpr_sprites.get("idle")
        if sprite:
            screen.blit(sprite, (0, 0))
            return

        pygame.draw.rect(screen, (150, 152, 156), (0, 0, W, 420))
        pygame.draw.rect(screen, (148, 108, 72), (0, 420, W, GRID_Y - 420))
        pygame.draw.line(screen, (45, 35, 25), (0, 420), (W, 420), 4)

        pygame.draw.rect(screen, (70, 76, 82), (220, 26, 840, 236), border_radius=4)
        pygame.draw.rect(screen, (238, 240, 242), (232, 38, 816, 212))

        pygame.draw.rect(screen, (132, 92, 62), (24, 300, 220, 150))
        pygame.draw.rect(screen, (45, 30, 20), (24, 300, 220, 150), 3)
        pygame.draw.rect(screen, (58, 62, 70), (1020, 265, 160, 195))
        pygame.draw.rect(screen, (25, 28, 34), (1020, 265, 160, 195), 3)

        press_dy = 6 if self.pose == "press" else 0
        pygame.draw.rect(screen, (48, 52, 66), (480, 435 + press_dy, 360, 62), border_radius=12)
        pygame.draw.rect(screen, (235, 238, 245), (480, 446 + press_dy, 110, 40))
        pygame.draw.rect(screen, (40, 52, 92), (485, 460 + press_dy, 95, 12))
        pygame.draw.circle(screen, (242, 206, 180), (435, 466), 36)
        pygame.draw.arc(screen, (35, 35, 42), (396, 428, 72, 76), 1.6, 4.7, 12)
        pygame.draw.rect(screen, (30, 30, 35), (420, 444, 16, 18), 2)
        pygame.draw.rect(screen, (30, 30, 35), (420, 466, 16, 18), 2)

        if self.pose == "breath":
            gx, gy = 505, 345
        elif self.pose == "press":
            gx, gy = 640, 325
        else:
            gx, gy = 640, 305

        pygame.draw.rect(screen, (52, 62, 88), (gx - 28, gy + 58, 56, 40), border_radius=6)
        pygame.draw.rect(screen, (226, 212, 188), (gx - 32, gy + 4, 64, 60), border_radius=10)
        pygame.draw.circle(screen, (112, 78, 58), (gx + 34, gy - 26), 22)
        pygame.draw.circle(screen, (248, 218, 198), (gx, gy - 24), 34)
        pygame.draw.arc(screen, (112, 78, 58), (gx - 36, gy - 60, 72, 54), 0.1, 3.0, 14)
        target_hand = (455, 455) if self.pose == "breath" else (590, 445 + press_dy)
        pygame.draw.line(screen, (226, 212, 188), (gx - 15, gy + 24), target_hand, 16)

    def _draw_rhythm(self, screen):
        self._draw_cpr_scene_area(screen)

        stage = self.stages[self.stage_index]
        self.skin.draw_panel(screen, (22, 18, 360, 46), radius=12)
        draw_text(screen, self.fonts["small"], f"{stage['name']}  ({self.rhythm_score:.1f}점)", (40, 30), GOLD)

        if self.debug_sync:
            self.skin.draw_panel(screen, (22, 72, 260, 38), radius=10)
            draw_text(screen, self.fonts["small"], f"[F1 DEBUG] {int(self.song_time_ms)} ms", (38, 80), COLOR_MISS)

        # 판정 텍스트는 상단 중앙에 배치 (우상단 호감도 HUD와 겹치지 않음)
        if self.judge_timer_ms > 0 and self.last_judge_text:
            draw_text_outlined(
                screen, self.big_font, self.last_judge_text,
                (W // 2, 78), self.last_judge_color, width=3, center=True
            )

        pygame.draw.rect(screen, (8, 9, 13), (0, GRID_Y, W, H - GRID_Y))
        pygame.draw.line(screen, GOLD, (0, GRID_Y), (W, GRID_Y), 3)

        margin_x = 18
        gap = 12
        cell_w = (W - margin_x * 2 - gap * 7) // 8
        cell_h = 132
        cell_y = GRID_Y + 22

        active_idx = None
        if self.song_time_ms >= stage["input_ms"][0] - JUDGE_WINDOWS["BAD"]:
            for i in range(8):
                if stage["judgments"][i] is None:
                    active_idx = i
                    break

        for i in range(8):
            cx = margin_x + i * (cell_w + gap)
            rect = pygame.Rect(cx, cell_y, cell_w, cell_h)
            judge = stage["judgments"][i]
            is_visible = self.song_time_ms >= stage["preview_ms"][i]
            is_active = (i == active_idx)

            if judge in ("PERFECT", "GOOD"):
                bg_color, border_color, border_w = CELL_BG_GREEN, COLOR_PERFECT, 4
            elif judge in ("BAD", "MISS"):
                bg_color, border_color, border_w = CELL_BG_RED, COLOR_MISS, 4
            elif is_active:
                bg_color, border_color, border_w = (26, 68, 38), (180, 255, 110), 4
            else:
                bg_color = CELL_BG_IDLE
                border_color = (75, 80, 96) if is_visible else (38, 42, 52)
                border_w = 2

            pygame.draw.rect(screen, bg_color, rect, border_radius=8)
            pygame.draw.rect(screen, border_color, rect, border_w, border_radius=8)

            if is_visible:
                key_char = stage["pattern"][i]
                draw_text(screen, self.key_font, key_char, (rect.x + 42, rect.centery), CREAM, center=True)
                if key_char == "Q":
                    draw_heart_icon(screen, rect.x + 100, rect.centery + 4, size=24)
                else:
                    draw_lips_icon(screen, rect.x + 102, rect.centery + 4, size=24)

            if is_active:
                ax, ay = rect.centerx, rect.top - 10
                tri = [(ax - 14, ay - 14), (ax + 14, ay - 14), (ax, ay + 4)]
                pygame.draw.polygon(screen, (190, 255, 80), tri)
                pygame.draw.polygon(screen, (20, 25, 20), tri, 2)

    def _draw_result(self, screen, mouse):
        screen.fill(DARK)
        self.skin.draw_panel(screen, (250, 75, 780, 485))

        score = self.last_result["score"]
        outcome = self.last_result["outcome"]
        if outcome == "success":
            headline, h_color = "심폐소생술 성공! (교수님 회복)", COLOR_PERFECT
        elif outcome == "amnesia":
            headline, h_color = "심폐소생술 미흡... (충격 발생)", (255, 200, 90)
        else:
            headline, h_color = "심폐소생술 실패... (긴급 이송)", COLOR_MISS

        draw_text_outlined(screen, self.fonts["large"], headline, (W // 2, 140), h_color, center=True)
        draw_text_outlined(screen, self.big_font, f"{score:.1f} / 100.0 점", (W // 2, 230), GOLD, center=True)

        stats = [
            ("PERFECT (2.5점)", self.counts["PERFECT"], COLOR_PERFECT),
            ("GOOD    (1.5점)", self.counts["GOOD"], COLOR_GOOD),
            ("BAD     (0.5점)", self.counts["BAD"], COLOR_BAD),
            ("MISS    (0.0점)", self.counts["MISS"], COLOR_MISS),
        ]
        for idx, (label, cnt, col) in enumerate(stats):
            y = 315 + idx * 48
            draw_text(screen, self.fonts["medium"], label, (410, y), col)
            draw_text(screen, self.fonts["medium"], f"{cnt} 회", (790, y), CREAM)

        self._draw_button(screen, "retry_game", "다시 도전하기 (R)", mouse)
        self._draw_button(screen, "to_ending", "결과 확인하기 ▶", mouse, primary=True)


# ──────────────────────────────────────────────
# 8. 단독 실행 테스트용 진입점
# ──────────────────────────────────────────────
if __name__ == "__main__":
    pygame.init()
    pygame.display.set_caption("11주차 단독 테스트 - 심폐소생술 리듬게임")
    screen = pygame.display.set_mode((W, H), pygame.SCALED)
    clock = pygame.time.Clock()

    font_path = None
    for name in ("malgungothic", "malgun gothic", "nanumgothic", "notosanscjkkr", "applegothic"):
        found = pygame.font.match_font(name)
        if found:
            font_path = found
            break
    fonts = {
        "small": pygame.font.Font(font_path, 21),
        "medium": pygame.font.Font(font_path, 25),
        "body": pygame.font.Font(font_path, 31),
        "large": pygame.font.Font(font_path, 40),
        "hud": pygame.font.Font(font_path, 15),
    }

    game = Week11(state=None, fonts=fonts)
    running = True
    while running:
        elapsed_ms = clock.tick(FPS)
        for event in pygame.event.get():
            if event.type == pygame.QUIT:
                running = False
            elif event.type == pygame.KEYDOWN and event.key == pygame.K_ESCAPE:
                running = False
            elif game.handle_event(event) == "complete":
                print(f"[11주차 종료] 결과={game.last_result}")
                running = False

        game.update(elapsed_ms)
        game.draw(screen)
        pygame.display.flip()

    pygame.quit()