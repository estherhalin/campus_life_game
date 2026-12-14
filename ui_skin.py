"""타이틀 화면(남색~보라 바탕 + 금색 장식)과 어울리는 UI 도우미 모음.

이미지 파일 없이 코드로 패널을 그려서 한 번만 만들고(캐시), 이후 프레임에서는 그 결과를 재사용한다.
campus_life 메인 파일과 같은 폴더에 두고 `from ui_skin import UISkin, draw_text_outlined` 로 불러 쓴다.
"""
import math
import pygame

# ── 타이틀 이미지에서 뽑은 색 ──
GOLD = (241, 209, 157)         # 금색 테두리/강조
GOLD_DARK = (176, 132, 70)     # 안쪽 가는 테두리 (금색보다 어둡게)
PANEL_TOP = (46, 38, 82)       # 패널 위쪽 (보랏빛 남색)
PANEL_BOTTOM = (20, 20, 46)    # 패널 아래쪽 (짙은 남색)
TAG_TOP = (170, 82, 150)       # 이름표 위쪽 (핑크 보라, 타이틀 글자의 그라데이션 느낌)
TAG_BOTTOM = (88, 54, 134)     # 이름표 아래쪽
OUTLINE = (28, 18, 46)         # 글씨 외곽선 색 (거의 검은 보라)
CREAM = (251, 248, 241)


def vertical_gradient(size, top, bottom, alpha=255):
    """위 색에서 아래 색으로 자연스럽게 변하는 표면을 만든다."""
    w, h = size
    surf = pygame.Surface(size, pygame.SRCALPHA)
    for y in range(h):
        t = y / (h - 1) if h > 1 else 0          # 0.0(맨 위) ~ 1.0(맨 아래)
        color = tuple(int(top[i] + (bottom[i] - top[i]) * t) for i in range(3)) + (alpha,)
        pygame.draw.line(surf, color, (0, y), (w, y))
    return surf


def round_corners(surf, radius):
    """표면의 네 모서리를 둥글게 잘라 낸다 (마스크와 알파값의 최솟값을 취하는 방식)."""
    mask = pygame.Surface(surf.get_size(), pygame.SRCALPHA)
    pygame.draw.rect(mask, (255, 255, 255, 255), mask.get_rect(), border_radius=radius)
    surf.blit(mask, (0, 0), special_flags=pygame.BLEND_RGBA_MIN)


def draw_diamond(surf, cx, cy, r, color):
    """모서리 장식용 작은 마름모."""
    pygame.draw.polygon(surf, color, [(cx, cy - r), (cx + r, cy), (cx, cy + r), (cx - r, cy)])


def make_panel(size, radius=18, top=PANEL_TOP, bottom=PANEL_BOTTOM, alpha=238):
    """그라데이션 바탕 + 금색 이중 테두리 + 모서리 장식이 있는 패널."""
    panel = vertical_gradient(size, top, bottom, alpha)
    round_corners(panel, radius)
    rect = panel.get_rect()
    pygame.draw.rect(panel, GOLD, rect, 3, border_radius=radius)                                   # 바깥 굵은 테두리
    pygame.draw.rect(panel, GOLD_DARK, rect.inflate(-14, -14), 1, border_radius=max(4, radius - 6)) # 안쪽 가는 테두리
    # 안쪽 테두리 네 모서리에 마름모 장식
    for cx, cy in ((9, 9), (rect.w - 10, 9), (9, rect.h - 10), (rect.w - 10, rect.h - 10)):
        draw_diamond(panel, cx, cy, 4, GOLD)
    return panel


def make_button(size, hover=False, primary=False, radius=14):
    """금색(강조) / 남색(일반) 그라데이션 버튼. hover면 조금 더 밝게."""
    if primary or hover:
        top, bottom = ((255, 232, 186), (233, 191, 128)) if hover else ((248, 220, 170), (222, 180, 118))
        border = (255, 244, 214)
    else:
        top, bottom, border = (66, 60, 108), (38, 36, 72), GOLD_DARK
    btn = vertical_gradient(size, top, bottom, 255)
    round_corners(btn, radius)
    pygame.draw.rect(btn, border, btn.get_rect(), 2, border_radius=radius)
    return btn


def draw_text_outlined(surface, font, text, xy, color=CREAM, outline=OUTLINE, width=2,
                       center=False, shadow=True):
    """외곽선(+그림자)이 있는 글씨. 배경이 복잡한 위에서도 또렷하게 읽힌다."""
    base = font.render(text, True, color)
    rect = base.get_rect(center=xy) if center else base.get_rect(topleft=xy)
    edge = font.render(text, True, outline)
    if shadow:
        surface.blit(edge, rect.move(0, width + 1))            # 아래로 살짝 떨어진 그림자
    for dx in range(-width, width + 1):                        # 8방향(+사이)으로 외곽선 색 글씨를 겹쳐 그림
        for dy in range(-width, width + 1):
            if dx or dy:
                surface.blit(edge, rect.move(dx, dy))
    surface.blit(base, rect)                                   # 마지막에 본래 색 글씨


def draw_next_arrow(surface, x, y, ticks):
    """대사가 다 나왔을 때 깜빡이며 위아래로 움직이는 ▼ 표시. (폰트에 ▼ 글자가 없어도 되도록 도형으로 그림)"""
    bob = int(3 * math.sin(ticks / 150))   # ticks = pygame.time.get_ticks()
    pygame.draw.polygon(surface, OUTLINE, [(x - 11, y - 7 + bob), (x + 11, y - 7 + bob), (x, y + 10 + bob)])
    pygame.draw.polygon(surface, GOLD, [(x - 8, y - 5 + bob), (x + 8, y - 5 + bob), (x, y + 7 + bob)])


# ── 호감도 표시 (오른쪽 위 HUD + 구간별 교수님 표정) ──
PINK_TOP = (255, 132, 178)
PINK_BOTTOM = (232, 76, 140)
BAR_EMPTY = (62, 64, 98)
FACE_SIZE = 196  # affection_faces.png 한 칸의 크기 (4칸이 가로로 나란히)


def affection_tier(value):
    """호감도 → 표정 번호. 0~24 냉정(0) / 25~49 무표정(1) / 50~74 미소(2) / 75~100 호감(3)"""
    return 0 if value < 25 else 1 if value < 50 else 2 if value < 75 else 3


def circle_crop(surf, diameter):
    """이미지를 동그랗게 잘라 낸다."""
    out = pygame.Surface((diameter, diameter), pygame.SRCALPHA)
    out.blit(pygame.transform.smoothscale(surf, (diameter, diameter)), (0, 0))
    mask = pygame.Surface((diameter, diameter), pygame.SRCALPHA)
    pygame.draw.circle(mask, (255, 255, 255, 255), (diameter // 2, diameter // 2), diameter // 2)
    out.blit(mask, (0, 0), special_flags=pygame.BLEND_RGBA_MIN)
    return out


def load_affection_faces(assets_dir, diameter=92):
    """assets/affection_faces.png(표정 4칸 가로 배열)를 [냉정, 무표정, 미소, 호감] 순서로 잘라 반환.
    이미지 크기가 달라도 가로를 4등분해서 자른다. 실패하면 이유를 출력하고 None을 반환."""
    path = assets_dir / "affection_faces.png"
    try:
        sheet = pygame.image.load(str(path)).convert_alpha()
    except (pygame.error, FileNotFoundError, OSError) as error:
        print(f"[호감도 표정] 이미지를 불러오지 못했어요: {path}  ({error})")
        return None

    cell_w = sheet.get_width() // 4
    cell_h = sheet.get_height()
    size = min(cell_w, cell_h)          # 칸 안에서 정사각형으로 가운데를 잘라냄
    faces = []
    for i in range(4):
        x = i * cell_w + (cell_w - size) // 2
        y = (cell_h - size) // 2
        faces.append(circle_crop(sheet.subsurface((x, y, size, size)), diameter))
    print(f"[호감도 표정] 불러오기 성공: {sheet.get_width()}x{sheet.get_height()} -> 칸당 {size}px")
    return faces


def draw_heart(surface, cx, cy, size, color):
    """도형으로 그린 하트 (폰트에 ♥ 글자가 없어도 되도록)."""
    r = size // 2
    pygame.draw.circle(surface, color, (cx - r // 2 - 1, cy - r // 3), r // 2 + 2)
    pygame.draw.circle(surface, color, (cx + r // 2 + 1, cy - r // 3), r // 2 + 2)
    pygame.draw.polygon(surface, color, [(cx - r - 2, cy - r // 6), (cx + r + 2, cy - r // 6), (cx, cy + r + 2)])


class UISkin:
    """패널·이름표·버튼을 한 번만 만들어 저장해 두고 재사용한다 (매 프레임 그라데이션을 다시 그리지 않도록)."""

    def __init__(self):
        self._cache = {}

    def draw_panel(self, surface, rect, radius=18, alpha=238):
        rect = pygame.Rect(rect)
        key = ("panel", rect.size, radius, alpha)
        if key not in self._cache:
            self._cache[key] = make_panel(rect.size, radius, alpha=alpha)
        surface.blit(self._cache[key], rect.topleft)

    def nameplate(self, text, font):
        """화자 이름표 표면을 반환. 이름 길이에 맞춰 폭이 자동으로 정해진다."""
        key = ("tag", text, id(font))
        if key not in self._cache:
            tw, th = font.size(text)
            size = (max(120, tw + 48), th + 16)
            tag = vertical_gradient(size, TAG_TOP, TAG_BOTTOM, 255)
            round_corners(tag, 12)
            pygame.draw.rect(tag, GOLD, tag.get_rect(), 2, border_radius=12)
            draw_text_outlined(tag, font, text, (size[0] // 2, size[1] // 2 - 1), CREAM, center=True, width=1, shadow=False)
            self._cache[key] = tag
        return self._cache[key]

    def draw_button(self, surface, rect, title, font, mouse, primary=False):
        rect = pygame.Rect(rect)
        hover = rect.collidepoint(mouse)
        key = ("btn", rect.size, hover, primary)
        if key not in self._cache:
            self._cache[key] = make_button(rect.size, hover, primary)
        surface.blit(self._cache[key], rect.topleft)
        active = hover or primary
        # 금색 버튼 위에서는 어두운 글씨, 남색 버튼 위에서는 밝은 글씨
        if active:
            text = font.render(title, True, (52, 34, 24))
            surface.blit(text, text.get_rect(center=rect.center))
        else:
            draw_text_outlined(surface, font, title, rect.center, CREAM, center=True, width=1, shadow=False)

    def draw_affection_hud(self, surface, value, fonts,
                           faces=None, topright=(1252, 20)):

        value = max(0, min(100, value))
        x1, y0 = topright

        # 호감도 패널 크기 축소
        panel = pygame.Rect(0, 0, 270, 54)
        panel.topright = (x1, y0 + 10)

        self.draw_panel(surface, panel, radius=16)

        # 교수님 얼굴 크기 축소
        center = (panel.x + 2, panel.centery)

        if faces:
            pygame.draw.circle(surface, GOLD_DARK, center, 39)
            pygame.draw.circle(surface, GOLD, center, 37, 3)
            pygame.draw.circle(surface, PANEL_BOTTOM, center, 34)

            face = faces[affection_tier(value)]
            face = pygame.transform.scale(face, (66, 66))
            surface.blit(face, face.get_rect(center=center))

        left = panel.x + (45 if faces else 15)

        # 작은 하트와 글씨
        draw_heart(surface, left + 6, panel.y + 15,
                   12, PINK_BOTTOM)

        draw_text_outlined(
            surface, fonts["hud"], "호감도",
            (left + 20, panel.y + 6),
            GOLD, width=1, shadow=False
        )

        # 작은 호감도 게이지
        gauge = pygame.Rect(left, panel.y + 32, 125, 11)
        gap = 3
        seg_w = (gauge.w - gap * 9) / 10

        for i in range(10):
            seg = pygame.Rect(
                round(gauge.x + i * (seg_w + gap)),
                gauge.y, round(seg_w), gauge.h
            )

            pygame.draw.rect(
                surface, BAR_EMPTY, seg,
                border_radius=3
            )

            fill = max(0.0, min(1.0, value / 10 - i))

            if fill > 0:
                part = pygame.Rect(
                    seg.x, seg.y,
                    max(1, round(seg.w * fill)), seg.h
                )

                surface.blit(
                    vertical_gradient(
                        part.size, PINK_TOP, PINK_BOTTOM
                    ),
                    part.topleft
                )

        # 호감도 숫자
        number = fonts["hud"].render(
            f"{int(round(value))}/100", True, CREAM
        )

        surface.blit(
            number,
            number.get_rect(
                topright=(panel.right - 12, panel.y + 6)
            )
        )