import pygame
from pathlib import Path


TITLE = "교수님의 돌발질문"
MODE = "story"

ANSWER_EVENT = "week4_answer"
COMPLETE_EVENT = "week4_completed"

ASSETS = Path(__file__).resolve().parent / "assets"

GOLD = (241, 209, 157)
CREAM = (251, 248, 241)
DARK = (23, 29, 49)
GREEN = (100, 220, 150)
MUTED = (174, 184, 204)


QUESTION = "range(5)를 실행하면 생성되는 숫자는?"

CHOICES = (
    "1, 2, 3, 4, 5",
    "0, 1, 2, 3, 4",
    "0, 1, 2, 3, 4, 5",
    "5"
)

CORRECT_ANSWER = 1


SCENES = (
    (
        ("내레이션", "어느덧 개강 4주차가 되었다."),
        ("친구", "요즘 파이썬 공부는 잘하고 있어?"),
        ("나", "응! 이번에는 꼭 교수님께 좋은 인상을 남길 거야."),
        ("친구", "첫 수업 때 지각한 거 만회하려고?"),
        ("나", "당연하지! 아직 포기할 수 없어!")
    ),

    (
        ("내레이션", "나는 수업이 끝날 때마다 도서관에서 파이썬을 공부했다."),
        ("나", "변수, 조건문, 반복문... 생각보다 어렵네."),
        ("나", "그래도 이번에는 제대로 준비하자."),
        ("내레이션", "교수님의 호감도를 회복하기 위해 열심히 공부했다.")
    ),

    (
        ("내레이션", "그리고 다시 찾아온 파이썬 응용 수업."),
        ("나", "오늘은 지각도 안 했고 복습도 완벽해!"),
        ("최웅 교수님", "오늘은 반복문에 대해서 알아보겠습니다."),
        ("나", "어제 공부했던 내용이다!")
    ),

    (
        ("최웅 교수님", "자, 그러면 지난 시간에 배운 내용을 확인해 볼까요?"),
        ("내레이션", "교수님은 강의실을 천천히 둘러보셨다."),
        ("최웅 교수님", "거기 학생, 한번 대답해 보세요."),
        ("나", "네?! 저요?"),
        ("내레이션", "순간 강의실의 모든 시선이 나에게 집중되었다.")
    ),

    (
        ("나", "침착하자... 분명히 공부했던 내용이야."),
        ("최웅 교수님", QUESTION),
        ("나", "정답은...")
    ),

    (
        ("최웅 교수님", "정확합니다. 잘 이해하고 있군요."),
        ("최웅 교수님", "지난번보다 훨씬 좋은 모습을 보여주는군요."),
        ("나", "감사합니다, 교수님!"),
        ("내레이션", "교수님께 처음으로 좋은 평가를 받았다."),
        ("나", "열심히 공부한 보람이 있어!")
    ),

    (
        ("최웅 교수님", "아쉽지만 정답은 아닙니다."),
        ("최웅 교수님", "range(5)는 0부터 4까지의 숫자를 생성합니다."),
        ("나", "아... 죄송합니다."),
        ("내레이션", "당황한 나머지 얼굴이 빨개졌다."),
        ("최웅 교수님", "괜찮습니다. 다음에는 정확하게 답해 보세요."),
        ("나", "네, 교수님. 더 열심히 공부하겠습니다."),
        ("내레이션", "아쉽게도 이번에는 호감도를 얻지 못했다.")
    )
)


class Week4:

    def __init__(  # ai활용 시작
        self,
        state,
        load_image,
        art_size,
        type_interval
    ):

        self.state = state
        self.type_interval = type_interval

        # 이미지 7장 불러오기
        self.art = []

        for number in range(1, 8):

            filename = self.find_image(
                f"week4_{number:02}"
            )

            self.art.append(
                load_image(filename, art_size)
            )

        # 게임 진행 상태
        self.scene_index = 0
        self.dialogue_index = 0
        self.elapsed = 0

        self.phase = "dialogue"

        self.selected_answer = None
        self.is_correct = False

        self.affection_change = 0
        self.affection_before = (
            self.state.professor_affection
        )

        # 선택지 버튼 위치
        self.choice_rects = [
            pygame.Rect(
                65,
                532 + index * 42,
                1150,
                38
            )
            for index in range(4)
        ]

        # 호감도 팝업 확인 버튼
        self.popup_button = pygame.Rect(
            530, 420, 220, 55
        )

        # 중복 호감도 획득 방지
        self.replay = (
            COMPLETE_EVENT
            in self.state.completed_events
        )  # ai활용 끝

    # 이미지 확장자 자동 검색
    def find_image(self, stem):  # ai활용 시작

        for path in ASSETS.iterdir():

            if (
                path.is_file()
                and path.stem.lower() == stem.lower()
                and path.suffix.lower()
                in (".png", ".jpg", ".jpeg")
            ):
                return path.name

        raise FileNotFoundError(
            f"이미지를 찾을 수 없습니다: {stem}"
        )  # ai활용 끝

    # 현재 장면의 대사
    def dialogue(self):

        return SCENES[self.scene_index]

    # 타이핑 효과
    def update(self, elapsed_ms):

        if self.phase == "dialogue":
            self.elapsed += elapsed_ms

    # 다음 대사 또는 장면
    def advance(self):

        if self.phase == "result":
            return "complete"

        if self.phase == "choice":
            return None

        if self.phase == "popup":

            self.phase = "dialogue"
            self.dialogue_index = 0
            self.elapsed = 0

            return None

        dialogue = self.dialogue()

        full_time = (
            len(dialogue[self.dialogue_index][1])
            * self.type_interval
        )

        # 출력 중인 대사를 즉시 완성
        if self.elapsed < full_time:

            self.elapsed = full_time

        # 다음 대사
        elif self.dialogue_index + 1 < len(dialogue):

            self.dialogue_index += 1
            self.elapsed = 0

        # 객관식 문제 표시
        elif self.scene_index == 4:

            self.phase = "choice"

        # 정답 또는 오답 장면 종료
        elif self.scene_index in (5, 6):

            self.state.advance(
                5,
                COMPLETE_EVENT
            )

            self.phase = "result"

        # 다음 장면
        else:

            self.scene_index += 1
            self.dialogue_index = 0
            self.elapsed = 0

        return None

    # 정답 및 오답 처리
    def select_answer(self, index):

        self.selected_answer = index

        self.is_correct = (
            index == CORRECT_ANSWER
        )

        self.affection_before = (
            self.state.professor_affection
        )

        if self.is_correct:

            # 정답 이미지 week4_06
            self.scene_index = 5

            # 호감도 10점 증가
            self.affection_change = (
                self.state.apply_affection(
                    ANSWER_EVENT,
                    10,
                    choice=index,
                    correct=True
                )
            )

            # 실제 점수가 증가했을 때만 팝업
            if self.affection_change > 0:
                self.phase = "popup"

            else:
                self.phase = "dialogue"

        else:

            # 오답 이미지 week4_07
            self.scene_index = 6

            # 오답은 호감도 변화 없음
            self.affection_change = (
                self.state.apply_affection(
                    ANSWER_EVENT,
                    0,
                    choice=index,
                    correct=False
                )
            )

            self.phase = "dialogue"

        self.dialogue_index = 0
        self.elapsed = 0

    # 키보드 및 마우스 입력
    def handle_event(self, event, next_button):  # ai활용 시작

        if event.type == pygame.KEYDOWN:

            if self.phase == "choice":

                keys = (
                    pygame.K_1,
                    pygame.K_2,
                    pygame.K_3,
                    pygame.K_4
                )

                if event.key in keys:

                    self.select_answer(
                        keys.index(event.key)
                    )

                return None

            if event.key in (
                pygame.K_RETURN,
                pygame.K_SPACE
            ):

                return self.advance()

        if event.type == pygame.MOUSEBUTTONDOWN:

            if event.button != 1:
                return None

            if self.phase == "choice":

                for index, rect in enumerate(
                    self.choice_rects
                ):

                    if rect.collidepoint(event.pos):

                        self.select_answer(index)
                        break

            elif self.phase == "popup":

                if self.popup_button.collidepoint(
                    event.pos
                ):

                    return self.advance()

            elif next_button.collidepoint(
                event.pos
            ):

                return self.advance()

        return None  # ai활용 끝

    # 오른쪽 상단 실시간 호감도
    def draw_affection(self, screen, fonts):  # ai활용 시작

        affection = self.state.professor_affection

        rect = pygame.Rect(
            900, 25, 345, 103
        )

        surface = pygame.Surface(
            rect.size,
            pygame.SRCALPHA
        )

        pygame.draw.rect(
            surface,
            (23, 29, 49, 235),
            surface.get_rect(),
            border_radius=16
        )

        screen.blit(surface, rect.topleft)

        pygame.draw.rect(
            screen,
            GOLD,
            rect,
            width=2,
            border_radius=16
        )

        font = fonts["small"]

        label = font.render(
            "교수님 호감도",
            True,
            GOLD
        )

        value = font.render(
            f"{affection} / 100",
            True,
            CREAM
        )

        screen.blit(label, (920, 40))

        screen.blit(
            value,
            value.get_rect(
                topright=(1225, 40)
            )
        )

        # 호감도 게이지 배경
        bar = pygame.Rect(
            920, 85, 305, 22
        )

        pygame.draw.rect(
            screen,
            (70, 79, 113),
            bar,
            border_radius=11
        )

        fill_width = int(
            bar.width * affection / 100
        )

        # 현재 호감도만큼 채우기
        if fill_width > 0:

            pygame.draw.rect(
                screen,
                GOLD,
                (
                    bar.x,
                    bar.y,
                    fill_width,
                    bar.height
                ),
                border_radius=11
            )  # ai활용 끝

    # 정답 시 호감도 상승 팝업
    def draw_popup(self, screen, fonts, mouse):  # ai활용 시작

        overlay = pygame.Surface(
            screen.get_size(),
            pygame.SRCALPHA
        )

        overlay.fill((0, 0, 0, 150))

        screen.blit(overlay, (0, 0))

        popup = pygame.Rect(
            340, 180, 600, 330
        )

        pygame.draw.rect(
            screen,
            DARK,
            popup,
            border_radius=22
        )

        pygame.draw.rect(
            screen,
            GOLD,
            popup,
            width=3,
            border_radius=22
        )

        font = fonts["medium"]
        small = fonts["small"]

        def centered(message, y, color, use_font):

            image = use_font.render(
                message,
                True,
                color
            )

            screen.blit(
                image,
                image.get_rect(center=(640, y))
            )

        centered(
            "정답입니다!",
            225,
            GOLD,
            font
        )

        centered(
            f"교수님 호감도 +{self.affection_change}",
            280,
            GREEN,
            font
        )

        centered(
            "교수님의 질문에 정확하게 답변했습니다.",
            330,
            CREAM,
            small
        )

        centered(
            f"{self.affection_before} → "
            f"{self.state.professor_affection}",
            375,
            GOLD,
            font
        )

        hover = self.popup_button.collidepoint(
            mouse
        )

        pygame.draw.rect(
            screen,
            (255, 230, 185) if hover else GOLD,
            self.popup_button,
            border_radius=12
        )

        centered(
            "확인",
            447,
            DARK,
            font
        )  # ai활용 끝

    # 결과 화면 내용
    def result_lines(self):

        result = (
            "정답" if self.is_correct else "오답"
        )

        return (
            f"돌발질문 결과: {result}    "
            f"호감도 변화: +{self.affection_change}점",

            f"현재 교수님 호감도  "
            f"{self.state.professor_affection} / 100"
        )

    # 객관식 및 결과 UI
    def draw_prompt(  # ai활용 시작
        self,
        screen,
        fonts,
        mouse,
        panel,
        text,
        button
    ):

        font = fonts["medium"]

        if self.phase == "choice":

            text(
                screen,
                fonts["small"],
                f"최웅 교수님 · {QUESTION}",
                (65, 490),
                GOLD
            )

            for index, rect in enumerate(
                self.choice_rects
            ):

                hover = rect.collidepoint(mouse)

                panel(
                    screen,
                    rect,
                    GOLD if hover else (49, 58, 83),
                    GOLD
                )

                text(
                    screen,
                    fonts["small"],
                    f"{index + 1}. {CHOICES[index]}",
                    rect.center,
                    DARK if hover else CREAM,
                    center=True
                )

            return

        if self.phase == "popup":

            self.draw_popup(
                screen,
                fonts,
                mouse
            )

            return

        if self.phase == "result":

            panel(
                screen,
                (44, 495, 1192, 144),
                (35, 43, 68),
                GOLD
            )

            text(
                screen,
                font,
                "4주차 결과",
                (69, 511),
                GOLD
            )

            for index, line in enumerate(
                self.result_lines()
            ):

                text(
                    screen,
                    font,
                    line,
                    (69, 553 + index * 35)
                )

            button(
                "next",
                "홈으로 ▶",
                mouse,
                primary=True
            )  # ai활용 끝