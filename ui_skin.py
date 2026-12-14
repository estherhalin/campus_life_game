# [직접] 시작 - 게임 구현에 필요한 라이브러리 불러오기
import math
import pygame
# [직접] 끝
# [AI: Claude] 시작 - 공통 UI 색상 설정 및 그래픽 요소 구현(그라데이션 패녈, 버튼, 이름표, 텍스트 외각선, 호감도 및 교수님 표정 표시)
GOLD = (241, 209, 157)
GOLD_DARK = (176, 132, 70)
PANEL_TOP = (46, 38, 82)
PANEL_BOTTOM = (20, 20, 46)
TAG_TOP = (170, 82, 150)
TAG_BOTTOM = (88, 54, 134)
OUTLINE = (28, 18, 46)
CREAM = (251, 248, 241)

def vertical_gradient(size, top, bottom, alpha=255):
    w, h = size
    surf = pygame.Surface(size, pygame.SRCALPHA)
    for y in range(h):
        t = y / (h - 1) if h > 1 else 0
        color = tuple(int(top[i] + (bottom[i] - top[i]) * t) for i in range(3)) + (alpha,)
        pygame.draw.line(surf, color, (0, y), (w, y))
    return surf


def round_corners(surf, radius):
    mask = pygame.Surface(surf.get_size(), pygame.SRCALPHA)
    pygame.draw.rect(mask, (255, 255, 255, 255), mask.get_rect(), border_radius=radius)
    surf.blit(mask, (0, 0), special_flags=pygame.BLEND_RGBA_MIN)


def draw_diamond(surf, cx, cy, r, color):
    pygame.draw.polygon(surf, color, [(cx, cy - r), (cx + r, cy), (cx, cy + r), (cx - r, cy)])


def make_panel(size, radius=18, top=PANEL_TOP, bottom=PANEL_BOTTOM, alpha=238):
    panel = vertical_gradient(size, top, bottom, alpha)
    round_corners(panel, radius)
    rect = panel.get_rect()
    pygame.draw.rect(panel, GOLD, rect, 3, border_radius=radius)
    pygame.draw.rect(panel, GOLD_DARK, rect.inflate(-14, -14), 1, border_radius=max(4, radius - 6))
    for cx, cy in ((9, 9), (rect.w - 10, 9), (9, rect.h - 10), (rect.w - 10, rect.h - 10)):
        draw_diamond(panel, cx, cy, 4, GOLD)
    return panel


def make_button(size, hover=False, primary=False, radius=14):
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
    base = font.render(text, True, color)
    rect = base.get_rect(center=xy) if center else base.get_rect(topleft=xy)
    edge = font.render(text, True, outline)
    if shadow:
        surface.blit(edge, rect.move(0, width + 1))
    for dx in range(-width, width + 1):
        for dy in range(-width, width + 1):
            if dx or dy:
                surface.blit(edge, rect.move(dx, dy))
    surface.blit(base, rect)


def draw_next_arrow(surface, x, y, ticks):
    bob = int(3 * math.sin(ticks / 150))
    pygame.draw.polygon(surface, OUTLINE, [(x - 11, y - 7 + bob), (x + 11, y - 7 + bob), (x, y + 10 + bob)])
    pygame.draw.polygon(surface, GOLD, [(x - 8, y - 5 + bob), (x + 8, y - 5 + bob), (x, y + 7 + bob)])


PINK_TOP = (255, 132, 178)
PINK_BOTTOM = (232, 76, 140)
BAR_EMPTY = (62, 64, 98)
FACE_SIZE = 196

# [직접] 시작 - 교수님 호감도 점수에 따른 표정 변화 구간 설정
def affection_tier(value):
    return 0 if value < 25 else 1 if value < 50 else 2 if value < 75 else 3
# [직접] 끝
# [AI: Claude] 시작 - 교수님 표정 이미지 처리 및 공통 UI 요소 구현
def circle_crop(surf, diameter):
    out = pygame.Surface((diameter, diameter), pygame.SRCALPHA)
    out.blit(pygame.transform.smoothscale(surf, (diameter, diameter)), (0, 0))
    mask = pygame.Surface((diameter, diameter), pygame.SRCALPHA)
    pygame.draw.circle(mask, (255, 255, 255, 255), (diameter // 2, diameter // 2), diameter // 2)
    out.blit(mask, (0, 0), special_flags=pygame.BLEND_RGBA_MIN)
    return out


def load_affection_faces(assets_dir, diameter=92):
    path = assets_dir / "affection_faces.png"
    try:
        sheet = pygame.image.load(str(path)).convert_alpha()
    except (pygame.error, FileNotFoundError, OSError) as error:
        print(f"[호감도 표정] 이미지를 불러오지 못했어요: {path}  ({error})")
        return None

    cell_w = sheet.get_width() // 4
    cell_h = sheet.get_height()
    size = min(cell_w, cell_h)
    faces = []
    for i in range(4):
        x = i * cell_w + (cell_w - size) // 2
        y = (cell_h - size) // 2
        faces.append(circle_crop(sheet.subsurface((x, y, size, size)), diameter))
    print(f"[호감도 표정] 불러오기 성공: {sheet.get_width()}x{sheet.get_height()} -> 칸당 {size}px")
    return faces


def draw_heart(surface, cx, cy, size, color):
    r = size // 2
    pygame.draw.circle(surface, color, (cx - r // 2 - 1, cy - r // 3), r // 2 + 2)
    pygame.draw.circle(surface, color, (cx + r // 2 + 1, cy - r // 3), r // 2 + 2)
    pygame.draw.polygon(surface, color, [(cx - r - 2, cy - r // 6), (cx + r + 2, cy - r // 6), (cx, cy + r + 2)])


class UISkin:

    def __init__(self):
        self._cache = {}

    def draw_panel(self, surface, rect, radius=18, alpha=238):
        rect = pygame.Rect(rect)
        key = ("panel", rect.size, radius, alpha)
        if key not in self._cache:
            self._cache[key] = make_panel(rect.size, radius, alpha=alpha)
        surface.blit(self._cache[key], rect.topleft)

    def nameplate(self, text, font):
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
        if active:
            text = font.render(title, True, (52, 34, 24))
            surface.blit(text, text.get_rect(center=rect.center))
        else:
            draw_text_outlined(surface, font, title, rect.center, CREAM, center=True, width=1, shadow=False)
            # [AI] 끝

    # [AI: Claude] 시작 - UISkin.draw_affection_hud: 오른쪽 위 호감도 HUD 그리기
    # [학생 수정] 호감도 패널·얼굴·게이지 크기를 작게 줄이고 위치를 조정함
    def draw_affection_hud(self, surface, value, fonts,
                           faces=None, topright=(1252, 20)):

        value = max(0, min(100, value))
        x1, y0 = topright

        panel = pygame.Rect(0, 0, 270, 54)
        panel.topright = (x1, y0 + 10)

        self.draw_panel(surface, panel, radius=16)

        center = (panel.x + 2, panel.centery)

        if faces:
            pygame.draw.circle(surface, GOLD_DARK, center, 39)
            pygame.draw.circle(surface, GOLD, center, 37, 3)
            pygame.draw.circle(surface, PANEL_BOTTOM, center, 34)

            face = faces[affection_tier(value)]
            face = pygame.transform.scale(face, (66, 66))
            surface.blit(face, face.get_rect(center=center))

        left = panel.x + (45 if faces else 15)

        draw_heart(surface, left + 6, panel.y + 15,
                   12, PINK_BOTTOM)

        draw_text_outlined(
            surface, fonts["hud"], "호감도",
            (left + 20, panel.y + 6),
            GOLD, width=1, shadow=False
        )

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

        number = fonts["hud"].render(
            f"{int(round(value))}/100", True, CREAM
        )

        surface.blit(
            number,
            number.get_rect(
                topright=(panel.right - 12, panel.y + 6)
            )
        )
        # [AI] 끝
