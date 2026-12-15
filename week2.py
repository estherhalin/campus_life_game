import pygame
from pathlib import Path


TITLE = "첫 수업부터 지각?!"
MODE = "story"

LATE_EVENT = "week2_late"
REPLY_EVENT = "week2_reply"
COMPLETE_EVENT = "week2_completed"

ASSETS = Path(__file__).resolve().parent / "assets"

GOLD = (241, 209, 157)
CREAM = (251, 248, 241)
DARK = (23, 29, 49)
RED = (255, 105, 115)
MUTED = (184, 192, 213)

CHOICES = (
    (
        "죄송합니다! 다음부터는 절대 지각하지 않겠습니다.",
        10,
        "바로 사과하는 태도는 좋습니다. 다음 수업에는 제시간에 오세요.",
    ),
    (
        "버스가 너무 늦게 와서요…",
        5,
        "그럴 수는 있지만, 다음부터는 여유 있게 출발하세요.",
    ),
    (
        "교수님을 뵐 생각에 잠을 설쳤습니다!",
        0,
        "농담은 그만하고 앉으세요. 수업 시간은 지켜야 합니다.",
    ),
)

SCENES = (
    (
        (
            "내레이션",
            "수강신청에 성공한 뒤 맞이한 첫 수업 날. 알람은 이미 멈춰 있었다.",
        ),
        (
            "나",
            "잠깐, 벌써 수업 시작 시간이잖아! 뛰어야겠다!",
        ),
    ),
    (
        (
            "내레이션",
            "숨을 고르며 강의실 문을 열었다. 학생들이 일제히 나를 쳐다봤다.",
        ),
        (
            "나",
            "…실례합니다.",
        ),
    ),
    (
        (
            "최웅 교수님",
            "첫 수업부터 늦었군요.",
        ),
        (
            "최웅 교수님",
            "수업 시간을 지키는 것은 학생의 기본입니다.",
        ),
        (
            "내레이션",
            "첫 수업부터 지각하다니… 교수님의 첫인상이 좋지 않은 것 같다.",
        ),
    ),
    (),
    (
        (
            "내레이션",
            "수업이 끝나자 노트에 이번 주 목표를 적었다.",
        ),
        (
            "나",
            "이번 주 목표는 파이썬 예제 복습하기. 다음 수업엔 꼭 10분 일찍 오자!",
        ),
    ),
)


class Week2:

    def __init__(  # ai활용 시작
        self,
        state,
        load_image,
        art_size,
        type_interval,
    ):

        self.state = state
        self.type_interval = type_interval

        # 이미지 자동 검색
        self.art = []

        for number in range(6, 11):

            filename = None

            for extension in (
                ".png",
                ".jpg",
                ".jpeg",
            ):

                candidate = (
                    f"scene_{number:02}{extension}"
                )

                if (ASSETS / candidate).exists():
                    filename = candidate
                    break

            if filename is None:

                raise FileNotFoundError(
                    f"이미지를 찾을 수 없습니다: "
                    f"scene_{number:02}"
                )

            self.art.append(
                load_image(filename, art_size)
            )

        # 선택지 버튼
        self.choice_rects = [
            pygame.Rect(
                65,
                533 + index * 55,
                1150,
                48,
            )
            for index in range(len(CHOICES))
        ]

        # 팝업 확인 버튼
        self.confirm_rect = pygame.Rect(
            530, 515, 220, 55
        )

        self.scene_index = 0
        self.dialogue_index = 0
        self.elapsed = 0

        self.phase = "dialogue"

        self.reply = None

        self.replay = (
            COMPLETE_EVENT
            in state.completed_events
        )

        self.late_change = 0
        self.reply_change = 0

        self.popup_before = 50
        self.popup_after = 0

        # 기존 저장 기록 확인
        late_event = state.completed_events.get(
            LATE_EVENT, {}
        )

        reply_event = state.completed_events.get(
            REPLY_EVENT
        )

        self.late_change = late_event.get(
            "change", 0
        )

        if reply_event is not None:

            self.reply = reply_event["choice"]

            self.reply_change = reply_event[
                "change"
            ]

            if not self.replay:
                self.scene_index = 3  # ai활용 끝

    # 현재 대사
    def dialogue(self):

        if self.scene_index == 3:

            index = (
                self.reply
                if self.reply is not None
                else 0
            )

            message, _, response = CHOICES[index]

            return (
                ("나", message),
                ("최웅 교수님", response),
                (
                    "내레이션",
                    "나는 고개를 숙여 사과하고 조용히 자리에 앉았다.",
                ),
            )

        return SCENES[self.scene_index]

    # 타이핑 효과
    def update(self, elapsed_ms):

        if self.phase == "dialogue":
            self.elapsed += elapsed_ms

    # 대사 및 장면 진행
    def advance(self):

        if self.phase == "result":
            return "complete"

        if self.phase == "choice":
            return None

        if self.phase == "penalty":

            self.confirm_penalty()
            return None

        dialogue = self.dialogue()

        full_time = (
            len(
                dialogue[self.dialogue_index][1]
            )
            * self.type_interval
        )

        # 대사 즉시 출력
        if self.elapsed < full_time:

            self.elapsed = full_time
            return None

        # 다음 대사
        if (
            self.dialogue_index + 1
            < len(dialogue)
        ):

            self.dialogue_index += 1
            self.elapsed = 0

            return None

        # 교수님 지각 지적 이후
        if self.scene_index == 2:

            if (
                LATE_EVENT
                not in self.state.completed_events
            ):

                self.popup_before = (
                    self.state.professor_affection
                )

                self.popup_after = self.popup_before - 50

                self.phase = "penalty"

            else:

                self.phase = "choice"

        # 마지막 장면
        elif (
            self.scene_index
            == len(SCENES) - 1
        ):

            if not self.replay:

                self.state.advance(
                    4,
                    COMPLETE_EVENT,
                )

            self.phase = "result"

        # 다음 이미지
        else:

            self.scene_index += 1
            self.dialogue_index = 0
            self.elapsed = 0

        return None

    # 지각 호감도 차감
    def confirm_penalty(self):

        if self.phase != "penalty":
            return

        if (
            LATE_EVENT
            not in self.state.completed_events
        ):

            self.late_change = (
                self.state.apply_affection(
                    LATE_EVENT,
                    -50,
                    reason="첫 수업 지각",
                )
            )

        self.phase = "choice"

    # 키보드 및 마우스 입력
    def handle_event(  # ai활용 시작
        self,
        event,
        next_button,
    ):

        # 호감도 감소 팝업
        if self.phase == "penalty":

            if event.type == pygame.KEYDOWN:

                if event.key in (
                    pygame.K_RETURN,
                    pygame.K_SPACE,
                ):

                    self.confirm_penalty()

            elif (
                event.type
                == pygame.MOUSEBUTTONDOWN
                and event.button == 1
            ):

                if self.confirm_rect.collidepoint(
                    event.pos
                ):

                    self.confirm_penalty()

            return None

        # 키보드 진행
        if event.type == pygame.KEYDOWN:

            if event.key in (
                pygame.K_RETURN,
                pygame.K_SPACE,
            ):

                return self.advance()

        # 마우스 입력
        if (
            event.type
            == pygame.MOUSEBUTTONDOWN
            and event.button == 1
        ):

            if self.phase == "choice":

                for index, rect in enumerate(
                    self.choice_rects
                ):

                    if rect.collidepoint(event.pos):

                        self.reply = index

                        if (
                            REPLY_EVENT
                            not in self.state.completed_events
                        ):

                            self.reply_change = (
                                self.state.apply_affection(
                                    REPLY_EVENT,
                                    CHOICES[index][1],
                                    choice=index,
                                )
                            )

                        self.scene_index = 3
                        self.dialogue_index = 0
                        self.elapsed = 0
                        self.phase = "dialogue"

                        break

            elif next_button.collidepoint(
                event.pos
            ):

                return self.advance()

        return None  # ai활용 끝

    # 결과창 문구
    def result_lines(self):

        total = (
            self.late_change
            + self.reply_change
        )

        return (
            (
                f"지각 {self.late_change:+d}점"
                f"    대답 {self.reply_change:+d}점"
                f"    총 변화 {total:+d}점"
            ),
            (
                f"현재 교수님 호감도 "
                f"{self.state.professor_affection} / 100"
            ),
        )

    # 호감도 감소 팝업 그리기
    def draw_penalty(  # ai활용 시작
        self,
        screen,
        fonts,
        mouse,
    ):

        overlay = pygame.Surface(
            screen.get_size(),
            pygame.SRCALPHA,
        )

        overlay.fill(
            (0, 0, 0, 175)
        )

        screen.blit(
            overlay,
            (0, 0),
        )

        popup = pygame.Rect(
            290, 135, 700, 465
        )

        pygame.draw.rect(
            screen,
            (30, 37, 59),
            popup,
            border_radius=20,
        )

        pygame.draw.rect(
            screen,
            GOLD,
            popup,
            width=2,
            border_radius=20,
        )

        # main.py에서 받은 한글 폰트 사용 (Mac에서도 한글이 깨지지 않도록)
        title_font = fonts["medium"]
        score_font = fonts["large"]
        body_font = fonts["small"]

        def centered(
            font,
            message,
            y,
            color,
        ):

            surface = font.render(
                message,
                True,
                color,
            )

            rect = surface.get_rect(
                center=(640, y)
            )

            screen.blit(surface, rect)

        # 팝업 제목
        centered(
            title_font,
            "호감도 감소 이벤트",
            180,
            GOLD,
        )

        # 감소 점수
        change = (
            self.popup_after
            - self.popup_before
        )

        centered(
            score_font,
            f"{change:+d}",
            255,
            RED,
        )

        centered(
            title_font,
            "첫 수업 지각",
            325,
            CREAM,
        )

        # 차감 이유
        centered(
            body_font,
            "첫 수업에 지각하여 교수님에게",
            375,
            MUTED,
        )

        centered(
            body_font,
            "좋지 않은 첫인상을 남겼습니다.",
            410,
            MUTED,
        )

        # 호감도 변화
        centered(
            title_font,
            (
                f"{self.popup_before}"
                f"  →  "
                f"{self.popup_after} / 100"
            ),
            465,
            CREAM,
        )

        # 확인 버튼
        hover = (
            self.confirm_rect.collidepoint(mouse)
        )

        button_color = (
            (255, 226, 181)
            if hover
            else GOLD
        )

        pygame.draw.rect(
            screen,
            button_color,
            self.confirm_rect,
            border_radius=12,
        )

        centered(
            body_font,
            "확인",
            542,
            DARK,
        )  # ai활용 끝

    # 선택지 및 결과 화면
    def draw_prompt(  # ai활용 시작
        self,
        screen,
        fonts,
        mouse,
        panel,
        text,
        button,
    ):

        font = fonts["medium"]

        # 호감도 감소 팝업
        if self.phase == "penalty":

            self.draw_penalty(
                screen,
                fonts,
                mouse,
            )

            return

        # 선택지 화면
        if self.phase == "choice":

            text(
                screen,
                fonts["small"],
                "최웅 교수님 · 지각한 이유가 뭔가요?",
                (65, 491),
                GOLD,
            )

            for rect, choice in zip(
                self.choice_rects,
                CHOICES,
            ):

                label = choice[0]

                hover = rect.collidepoint(
                    mouse
                )

                panel(
                    screen,
                    rect,
                    (
                        GOLD
                        if hover
                        else (49, 58, 83)
                    ),
                    GOLD,
                )

                text(
                    screen,
                    font,
                    label,
                    rect.center,
                    DARK if hover else CREAM,
                    center=True,
                )

            return

        # 2주차 결과창
        panel(
            screen,
            (44, 495, 1192, 144),
            (35, 43, 68),
            GOLD,
        )

        text(
            screen,
            font,
            "2주차 결과",
            (69, 511),
            GOLD,
        )

        for index, line in enumerate(
            self.result_lines()
        ):

            text(
                screen,
                font,
                line,
                (69, 553 + index * 35),
            )

        button(
            "next",
            "홈으로 ▶",
            mouse,
            primary=True,
        )  # ai활용 끝