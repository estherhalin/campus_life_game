# [직접] 시작 - 스토리 모드 설정(MODE)·제목(TITLE)·인트로 대사 5장면(SCENES) 전체
import pygame
MODE = "story"
TITLE = "새 학기의 시작"

SCENES = (
    (
        ("친구", "너 이번 학기 어떤 교수님 수업 들을 거야?"),
        ("나", "나? 당연히 최웅 교수님 수업 아니겠어~?"),
        ("친구", "역시... 그 전설의 웅교수님?"),
    ),
    (
        ("학생 A", "헉! 웅교수님이다!"),
        ("학생 B", "잠깐, 교수님 뒤에 후광이...?!"),
        ("내레이션", "교수님이 캠퍼스를 지나가자 모두의 발걸음이 멈췄다."),
    ),
    (
        ("학생 C", "이번 학기엔 꼭 웅교수님 수업 듣고 싶어!"),
        ("학생 D", "나도! 수강신청 날만 기다리고 있어."),
        ("나", "와... 진짜 인기 엄청나시네."),
    ),
    (
        ("친구", "파이썬 응용, 정원 40명..."),
        ("친구", "신청 희망자가 무려 128명이라고?!"),
        ("나", "이거 수강신청이 아니라 티켓팅이잖아...!"),
    ),
    (
        ("나", "좋아. 경쟁자가 아무리 많아도..."),
        ("나", "이번 학기엔 꼭 웅교수님 수업을 듣겠어!"),
        ("내레이션", "그리고 마침내, 운명의 수강신청 날이 다가왔다."),
    ),
)
# [직접] 끝


# [AI: Claude] 시작 - Week0 클래스: 대사 진행·타이핑 시간 계산·키/마우스 입력 처리
class Week0:
    def __init__(self, state, load_image, art_size, type_interval):
        self.state = state
        self.type_interval = type_interval
        self.art = [load_image(f"scene_{i:02}.jpg", art_size) for i in range(1, 6)]
        self.scene_index = 0
        self.dialogue_index = 0
        self.elapsed = 0
        self.phase = "dialogue"

    def dialogue(self):
        return SCENES[self.scene_index]

    def update(self, elapsed_ms):
        if self.phase == "dialogue":
            self.elapsed += elapsed_ms

    def advance(self):
        dialogue = self.dialogue()
        full_time = len(dialogue[self.dialogue_index][1]) * self.type_interval
        if self.elapsed < full_time:
            self.elapsed = full_time
            return None
        if self.dialogue_index + 1 < len(dialogue):
            self.dialogue_index += 1
            self.elapsed = 0
        elif self.scene_index + 1 < len(SCENES):
            self.scene_index += 1
            self.dialogue_index = 0
            self.elapsed = 0
        else:
            return "complete"
        return None

    def handle_event(self, event, next_button):
        if event.type == pygame.KEYDOWN and event.key in (pygame.K_RETURN, pygame.K_SPACE, pygame.K_RIGHT):
            return self.advance()
        if event.type == pygame.MOUSEBUTTONDOWN and event.button == 1:
            if next_button.collidepoint(event.pos):
                return self.advance()
        return None

    def draw_prompt(self, screen, fonts, mouse, panel, text, button):
        pass
        # [AI] 끝
