"""A cinematic pixel-art Christmas greeting. Run: python main.py"""

import argparse
import math
import os
import random

import numpy as np
import pygame

W, H = 640, 360
WINDOW = (960, 540)
PIXEL_SIZE = (320, 180)
TAU = math.tau
GOLD = (255, 200, 92)
PALETTE = [
    GOLD,
    (255, 76, 101),
    (85, 204, 255),
    (165, 115, 255),
    (113, 255, 179),
    (235, 244, 255),
]


def ramp(t, start, end):
    x = max(0, min(1, (t - start) / (end - start)))
    return x * x * (3 - 2 * x)


def star_points(x, y, radius, n=5):
    return [
        (
            x
            + math.cos(-math.pi / 2 + i * math.pi / n)
            * radius
            * (1 if i % 2 == 0 else 0.43),
            y
            + math.sin(-math.pi / 2 + i * math.pi / n)
            * radius
            * (1 if i % 2 == 0 else 0.43),
        )
        for i in range(n * 2)
    ]


class Glow:
    """Quantized additive halos; all brightness variants are cached."""

    def __init__(self):
        self.cache = {}

    def draw(self, surface, pos, color, radius, power=1):
        radius = max(2, int(radius))
        level = max(0, min(8, round(power * 8)))
        if not level:
            return
        key = (color, radius, level)
        if key not in self.cache:
            a = np.arange(-radius, radius + 1, dtype=np.float32)
            d = np.sqrt(a[:, None] ** 2 + a[None, :] ** 2) / radius
            intensity = np.floor(np.maximum(0, 1 - d) ** 2 * 7) / 7 * level / 8
            rgb = np.stack([intensity * c for c in color], axis=2).astype(
                "uint8"
            )
            self.cache[key] = pygame.surfarray.make_surface(rgb).convert()
        surface.blit(
            self.cache[key],
            (int(pos[0]) - radius, int(pos[1]) - radius),
            special_flags=pygame.BLEND_RGB_ADD,
        )


def spark(surface, x, y, color, size=2):
    x, y = int(x), int(y)
    pygame.draw.line(surface, color, (x - size, y), (x + size, y))
    pygame.draw.line(surface, color, (x, y - size), (x, y + size))
    surface.set_at(
        (max(0, min(W - 1, x)), max(0, min(H - 1, y))), (255, 250, 219)
    )


class Landscape:
    FOREST_TOP = 222
    FOREST_HALF_CYCLE = 0.5

    METEOR_PERIOD = 10
    METEOR_PATHS = (
        (0.10, 0.88, (22, 20), (211, 75)),
        (0.80, 0.96, (613, 18), (404, 63)),
        (1.95, 0.76, (122, 22), (276, 67)),
        (3.15, 0.90, (462, 18), (303, 58)),
        (4.47, 0.83, (17, 35), (181, 100)),
        (5.63, 1.02, (624, 21), (419, 66)),
        (6.16, 0.74, (65, 13), (209, 57)),
        (7.48, 0.92, (221, 19), (38, 83)),
        (8.85, 0.88, (557, 13), (352, 61)),
    )

    def __init__(self, rng, glow):
        self.stars = [
            (
                rng.randrange(W),
                rng.randrange(265),
                rng.random(),
                rng.random() * TAU,
            )
            for _ in range(1800)
        ]
        self.image = pygame.Surface((W, H)).convert()
        for y in range(H):
            k = y / H
            pygame.draw.line(
                self.image,
                (2 + int(7 * k), 5 + int(17 * k), 17 + int(31 * k)),
                (0, y),
                (W, y),
            )
        self.foreground = pygame.Surface(
            (W, H), pygame.SRCALPHA
        ).convert_alpha()
        for layer in range(3):
            base = 207 + layer * 24
            points = [(-20, 290)]
            peaks = []
            for x in range(-30, W + 50, 48):
                y = base - rng.randrange(20, 64)
                points.append((x, y))
                peaks.append((x, y))
            points += [(W + 20, H), (-20, H)]
            color = [(12, 23, 52), (16, 32, 67), (19, 43, 78)][layer]
            pygame.draw.polygon(self.foreground, color, points)
            for i, (x, y) in enumerate(peaks[:-1]):
                nx, ny = peaks[i + 1]
                pygame.draw.polygon(
                    self.foreground,
                    (26 + layer * 5, 43 + layer * 6, 76 + layer * 9),
                    [
                        (x, y),
                        (x + 17, y + 22),
                        (x + 9, y + 17),
                        (x + 3, y + 27),
                        (x - 13, y + 19),
                    ],
                )
                pygame.draw.polygon(
                    self.foreground,
                    (9 + layer * 4, 18 + layer * 5, 43 + layer * 8),
                    [(x, y + 3), (nx, ny), (x + 22, y + 66)],
                )
                for _ in range(25):
                    xx, yy = (
                        x + rng.randrange(-12, 22),
                        y + rng.randrange(20, 65),
                    )
                    pygame.draw.line(
                        self.foreground, color, (xx, yy), (xx + 2, yy)
                    )
        for x in list(range(35, 237, 25)) + list(range(416, 605, 27)):
            base = 268 + rng.randrange(-6, 7)
            width, height = rng.randrange(15, 23), rng.randrange(15, 28)
            pygame.draw.rect(
                self.foreground,
                (37, 39, 57),
                (x, base - height, width, height),
            )
            pygame.draw.polygon(
                self.foreground,
                (99, 129, 151),
                [
                    (x - 3, base - height),
                    (x + width // 2, base - height - 12),
                    (x + width + 3, base - height),
                ],
            )
            pygame.draw.lines(
                self.foreground,
                (175, 199, 205),
                False,
                [
                    (x - 3, base - height - 1),
                    (x + width // 2, base - height - 12),
                    (x + width + 2, base - height - 1),
                ],
                2,
            )
            pygame.draw.rect(
                self.foreground,
                (50, 50, 66),
                (x + width - 5, base - height - 13, 3, 9),
            )
            for wx in range(x + 3, x + width - 2, 7):
                pygame.draw.rect(
                    self.foreground,
                    (240, 177, 90),
                    (wx, base - height + 5, 4, 6),
                )
                pygame.draw.line(
                    self.foreground,
                    (94, 66, 51),
                    (wx + 2, base - height + 5),
                    (wx + 2, base - height + 10),
                )
                glow.draw(
                    self.foreground,
                    (wx + 2, base - height + 8),
                    (95, 49, 19),
                    8,
                    0.5,
                )
        forest_light = pygame.Surface((W, 290 - self.FOREST_TOP)).convert()
        forest_light.fill((0, 0, 0))
        for layer in range(2):
            for _ in range(85):
                x = rng.randrange(W)
                if 250 < x < 390:
                    continue
                base = 278 + layer * 13 + rng.randrange(7)
                height = rng.randrange(18, 47)
                pygame.draw.line(
                    self.foreground,
                    (14, 29, 44),
                    (x, base - height),
                    (x, base),
                    2,
                )
                for j in range(8):
                    yy = base - height + j * height / 9
                    width = (j + 2) * height / 28
                    light_y = yy - self.FOREST_TOP
                    pygame.draw.polygon(
                        self.foreground,
                        (7 + layer * 3, 18 + layer * 5, 40 + layer * 7),
                        [
                            (x, yy - 4),
                            (x - width, yy + 8),
                            (x + width, yy + 8),
                        ],
                    )
                    pygame.draw.polygon(
                        forest_light,
                        (6 + layer * 3, 28 + layer * 4, 62 + layer * 9),
                        [
                            (x, light_y - 4),
                            (x - width, light_y + 8),
                            (x + width, light_y + 8),
                        ],
                    )
                    if j % 2 == 0:
                        pygame.draw.line(
                            self.foreground,
                            (17, 39, 77),
                            (x - width, yy + 7),
                            (x - 1, yy + 4),
                        )
                        pygame.draw.line(
                            forest_light,
                            (27, 84, 152),
                            (x - width, light_y + 7),
                            (x - 1, light_y + 4),
                        )
                        pygame.draw.line(
                            forest_light,
                            (20, 61, 130),
                            (x + 2, light_y + 4),
                            (x + width, light_y + 7),
                        )
        light_pixels = pygame.surfarray.array3d(forest_light)
        self.forest_frames = tuple(
            pygame.surfarray.make_surface(
                (light_pixels * level / 16).astype(np.uint8)
            ).convert()
            for level in np.arange(17, dtype=np.float32)
        )
        for y in range(290, H):
            k = (y - 290) / 70
            pygame.draw.line(
                self.foreground,
                (13 + int(9 * k), 29 + int(13 * k), 60 + int(18 * k)),
                (0, y),
                (W, y),
            )
        for _ in range(2200):
            x, y = rng.randrange(W), rng.randrange(291, H)
            pygame.draw.line(
                self.foreground,
                rng.choice([(26, 52, 92), (34, 70, 120), (48, 89, 139)]),
                (x, y),
                (x + rng.randrange(1, 4), y),
            )
        for _ in range(100):
            x, y = rng.randrange(240, 405), rng.randrange(309, 352)
            pygame.draw.line(
                self.foreground,
                (44, 84, 86),
                (x, y),
                (x + rng.randrange(2, 12), y),
            )
        self.moon = pygame.Surface((59, 59), pygame.SRCALPHA).convert_alpha()
        for y in range(59):
            for x in range(59):
                d = math.hypot(x - 29, y - 29)
                if d < 24:
                    c = rng.choice(
                        [(198, 218, 222), (183, 207, 217), (214, 230, 228)]
                    )
                    self.moon.set_at((x, y), c)
        for _ in range(22):
            x, y = rng.randrange(12, 47), rng.randrange(12, 47)
            if math.hypot(x - 29, y - 29) < 19:
                r = rng.randrange(1, 4)
                pygame.draw.circle(self.moon, (142, 174, 192), (x, y), r)
                pygame.draw.line(
                    self.moon, (225, 236, 229), (x - r, y + 1), (x, y + r)
                )
        self.moon = pygame.transform.scale(self.moon, (81, 81))
        self.aurora = pygame.Surface((W, 160)).convert()

    def draw(self, surface, t, glow):
        surface.blit(self.image, (0, 0))
        self.aurora.fill((0, 0, 0))
        for x in range(0, W, 3):
            wave = math.sin(x * 0.012 + t * 0.13)
            top = 79 + wave * 19 + math.sin(x * 0.026 - t * 0.19) * 9
            length = 20 + int(17 * (1 + math.sin(x * 0.017 + t * 0.2)))
            for j in range(0, length, 3):
                a = math.sin(math.pi * j / length) * (
                    0.45 + 0.55 * math.sin(x * 0.02 + t * 0.1) ** 2
                )
                pygame.draw.line(
                    self.aurora,
                    (int(7 * a), int(34 * a), int((25 + 12 * wave) * a)),
                    (x, top + j),
                    (x + 2, top + j),
                    2,
                )
        surface.blit(self.aurora, (0, 0), special_flags=pygame.BLEND_RGB_ADD)
        for x, y, delay, phase in self.stars:
            a = ramp(t, 2 + delay * 2, 3 + delay * 2) * (
                0.25 + 0.6 * math.sin(t * 0.6 + phase) ** 2
            )
            surface.set_at((x, y), (int(140 * a), int(176 * a), int(220 * a)))
        self.draw_meteors(surface, t, glow)
        glow.draw(surface, (528, 108), (37, 66, 114), 88, 0.8)
        surface.blit(self.moon, (488, 68))
        surface.blit(self.foreground, (0, 0))
        cycle = 0.5 + 0.5 * math.cos(math.pi * t / self.FOREST_HALF_CYCLE)
        light = self.forest_frames[
            round(cycle * (len(self.forest_frames) - 1))
        ]
        surface.blit(
            light, (0, self.FOREST_TOP), special_flags=pygame.BLEND_RGB_ADD
        )
        for j in range(14):
            x = (j * 77 + t * (1 + j % 3)) % (W + 120) - 60
            y = 278 + j % 4 * 5
            pygame.draw.line(
                surface, (40, 65, 82), (x, y), (x + 24 + j % 5 * 7, y)
            )

    def draw_meteors(self, surface, t, glow):
        for start, duration, (x0, y0), (x1, y1) in self.METEOR_PATHS:
            age = (t - start) % self.METEOR_PERIOD
            if age > duration + 0.27:
                continue
            dx, dy = x1 - x0, y1 - y0
            # Place dots at earlier points along the same path and let them fade in place.
            for i in range(12, 0, -1):
                sample = age - i * 0.022
                if not 0 < sample < duration:
                    continue
                visibility = ramp(sample, 0, 0.09) * (
                    1 - ramp(sample, duration * 0.72, duration)
                )
                power = visibility * (1 - i / 13) ** 1.4
                if power < 0.12:
                    continue
                progress = sample / duration
                x, y = round(x0 + dx * progress), round(y0 + dy * progress)
                color = tuple(
                    round(channel * power) for channel in (149, 207, 252)
                )
                pygame.draw.rect(surface, color, (x, y, 2 if i < 5 else 1, 2))
            strength = ramp(age, 0, 0.09) * (
                1 - ramp(age, duration * 0.73, duration)
            )
            if strength > 0.12:
                x, y = (
                    round(x0 + dx * age / duration),
                    round(y0 + dy * age / duration),
                )
                glow.draw(surface, (x, y), (123, 189, 255), 11, strength * 0.9)
                white = tuple(
                    round(channel * strength) for channel in (234, 248, 255)
                )
                pygame.draw.rect(surface, white, (x, y, 3, 2))


class Tree:
    CENTER = 320
    TURN_SECONDS = 14
    STAR_TIME = 2.55
    TEXTURE_STEPS = 720
    WHITE = (255, 252, 239)

    def __init__(self, rng):
        self.bounds = pygame.Rect(224, 104, 192, 217)
        self.center = self.CENTER - self.bounds.x
        front = self.draw_boughs(rng)
        back = self.draw_boughs(random.Random(rng.getrandbits(32)))
        self.canopy = front.copy()
        self.prepare_canopy(front, back)
        self.lights = pygame.Surface((W, H)).convert()
        bulb_points, bulb_colors, bulb_flicker = [], [], []
        for _ in range(2200):
            y = rng.uniform(119, 307)
            bulb_points.append(
                self.orbit(y, rng.random() * TAU, rng.uniform(0.7, 1))
            )
            bulb_colors.append(rng.choice(PALETTE))
            bulb_flicker.append((rng.random() * TAU, rng.uniform(0.8, 8)))
        self.bulb_points = np.array(bulb_points).T
        self.bulb_colors = np.array(bulb_colors)
        self.bulb_flicker = np.array(bulb_flicker).T
        bulb_indices = np.arange(len(bulb_points))
        self.white_bulbs = bulb_indices % 5 < 2
        self.bulb_colors[self.white_bulbs] = self.WHITE
        self.halo_bulbs = bulb_indices[
            (bulb_indices % 7 == 0)
            | (self.white_bulbs & (bulb_indices % 11 == 0))
        ]
        self.ornaments = []
        for i in range(72):
            y = rng.uniform(142, 304)
            point = self.orbit(y, rng.random() * TAU)
            color = rng.choice(PALETTE[:4])
            ornament = self.decoration(i, color, rng.randrange(2, 4))
            self.ornaments.append((point, ornament, color, rng.random() * TAU))
        self.garland = [
            self.orbit(137 + 168 * i / 320, i * TAU / 40, 0.97)
            for i in range(321)
        ]

    def draw_boughs(self, rng):
        image = pygame.Surface(
            self.bounds.size, pygame.SRCALPHA
        ).convert_alpha()
        for layer in range(22):
            y = 124 + layer * 8.1 - self.bounds.y
            half = 7 + layer * 3.75
            outline = [(self.center, y - 18)]
            for j in range(13):
                x = -half + 2 * half * j / 12
                outline.append(
                    (
                        self.center + x,
                        y + 12 + abs(x) / half * 7 + rng.randrange(-3, 3),
                    )
                )
            pygame.draw.polygon(image, (5, 42 + layer % 3 * 4, 31), outline)
            for _ in range(180):
                x = rng.uniform(-half, half)
                yy = y + abs(x) / half * 13 + rng.uniform(-7, 10)
                color = rng.choice(
                    [
                        (8, 65, 44),
                        (13, 83, 52),
                        (17, 104, 62),
                        (28, 125, 71),
                        (49, 147, 85),
                        (61, 155, 99),
                    ]
                )
                length = rng.randrange(2, 7)
                pygame.draw.line(
                    image,
                    color,
                    (self.center + x, yy),
                    (self.center + x + math.copysign(length, x), yy + 2),
                )
                if rng.random() < 0.22:
                    image.set_at(
                        (int(self.center + x), int(yy)), (79, 155, 116)
                    )
            for j in range(7):
                x = self.center - half + j * half / 3
                yy = y + 14 + abs(x - self.center) / half * 4
                if j % 2 == layer % 2:
                    pygame.draw.line(
                        image, (125, 175, 171), (x, yy), (x + 4, yy - 1)
                    )
        return image

    def prepare_canopy(self, front, back):
        # Unwrap two painted faces into a full turn. Each row has its own radius.
        front_alpha = pygame.surfarray.array_alpha(front)
        back_alpha = pygame.surfarray.array_alpha(back)
        front_pixels = pygame.surfarray.array3d(front)
        back_pixels = pygame.surfarray.array3d(back)
        columns = np.arange(self.bounds.w)[:, None]
        offsets = columns - self.center
        widths = np.where(front_alpha > 0, np.abs(offsets), 0).max(axis=0)
        self.row_width = np.maximum(1, widths)
        self.canopy_x, self.canopy_y = np.nonzero(front_alpha)
        across = (self.canopy_x - self.center) / self.row_width[self.canopy_y]
        visible_angles = np.arcsin(across)
        self.canopy_angles = np.rint(
            (visible_angles / TAU + 0.25) * self.TEXTURE_STEPS
        ).astype(int)
        angles = (
            np.arange(self.TEXTURE_STEPS)[:, None] * TAU / self.TEXTURE_STEPS
            - math.pi / 2
        )
        texture_y = np.arange(self.bounds.h)

        # Fill holes in the texture source so a turning branch never snaps back to
        # the front face. The canopy's original alpha still shapes its silhouette.
        def fill_texels(rgb, alpha):
            occupied = alpha > 0
            left = np.maximum.accumulate(
                np.where(occupied, columns, -2 * self.bounds.w), axis=0
            )
            right = np.minimum.accumulate(
                np.where(occupied, columns, 3 * self.bounds.w)[::-1], axis=0
            )[::-1]
            nearest = np.where(columns - left <= right - columns, left, right)
            return rgb[np.clip(nearest, 0, self.bounds.w - 1), texture_y]

        front_filled = fill_texels(front_pixels, front_alpha)
        back_filled = fill_texels(back_pixels, back_alpha)
        back_filled[:, ~back_alpha.any(axis=0)] = front_filled[
            :, ~back_alpha.any(axis=0)
        ]
        # Subpixel sampling and a short blend at each seam are baked into the atlas.
        sine = np.sin(angles)
        face_position = np.arcsin(sine) * 2 / math.pi
        texture_x = (
            self.center + (0.65 * face_position + 0.35 * sine) * self.row_width
        )
        left = np.floor(texture_x).astype(int)
        right = np.minimum(left + 1, self.bounds.w - 1)
        fraction = (texture_x - left)[..., None]

        def sample(rgb):
            return (
                rgb[left, texture_y] * (1 - fraction)
                + rgb[right, texture_y] * fraction
            )

        blend = np.clip(0.5 + np.cos(angles) * 2.5, 0, 1)
        blend = (blend * blend * (3 - 2 * blend))[..., None]
        self.texture = np.rint(
            sample(front_filled) * blend + sample(back_filled) * (1 - blend)
        ).astype(np.uint8)

        # Light from the trunk stays inside the silhouette. Gaps between the sloping
        # boughs let through stronger pockets of light than the surrounding needles.
        height = self.canopy_y
        core_offset = 0.12 * np.sin(height * 0.19)
        core = np.exp(-(((across - core_offset) / 0.55) ** 2))
        bough_height = (
            height - 4 * across**2 + 1.6 * np.sin(height * 0.23 + across * 4.5)
        )
        gaps = (0.5 + 0.5 * np.cos(bough_height * TAU / 8.1)) ** 4
        pockets = 0.56 + 0.44 * np.sin(height * 0.24 + across * 7) ** 2
        self.inner_light = (core * (0.26 + 0.83 * gaps * pockets)).astype(
            np.float32
        )
        self.light_tint = np.array(self.WHITE, dtype=np.float32)

    def orbit(self, y, azimuth, scale=1):
        radius = (
            min(
                (y - 109) * 0.43, self.row_width[int(y) - self.bounds.y] * 0.92
            )
            * scale
        )
        return radius * math.sin(azimuth), y, radius * math.cos(azimuth)

    def decoration(self, i, color, radius):
        sprite = pygame.Surface((13, 14), pygame.SRCALPHA).convert_alpha()
        if i % 9 == 0:
            pygame.draw.lines(
                sprite,
                (255, 233, 207),
                False,
                [(4, 11), (4, 4), (5, 2), (8, 2), (9, 4), (9, 6)],
                2,
            )
            for y in (5, 8, 11):
                pygame.draw.line(sprite, (206, 55, 74), (3, y), (5, y - 1))
        elif i % 9 == 4:
            pygame.draw.polygon(
                sprite, (221, 155, 51), [(5, 3), (2, 9), (10, 9), (7, 3)]
            )
            pygame.draw.line(sprite, (255, 220, 124), (2, 9), (10, 9))
            sprite.set_at((6, 11), (255, 206, 93))
        else:
            pygame.draw.line(
                sprite, (166, 129, 61), (6, 4 - radius), (6, 7 - radius)
            )
            pygame.draw.circle(
                sprite, tuple(int(c * 0.35) for c in color), (7, 8), radius + 1
            )
            pygame.draw.circle(sprite, color, (6, 7), radius)
            sprite.set_at((5, 6), (255, 239, 201))
        return sprite

    def draw(self, surface, t, glow):
        turns = (t / self.TURN_SECONDS) % 1
        sine, cosine = math.sin(turns * TAU), math.cos(turns * TAU)
        pulse = 0.94 + 0.06 * math.sin(t * 1.8)
        reveal = ramp(t, 0.05, self.STAR_TIME)
        cutoff = 321 - 226 * reveal
        ignition = ramp(t, self.STAR_TIME, self.STAR_TIME + 0.4)
        power = 0.24 + 0.76 * ignition
        texture_index = (
            self.canopy_angles - round(turns * self.TEXTURE_STEPS)
        ) % self.TEXTURE_STEPS
        foliage = self.texture[texture_index, self.canopy_y]
        transmission = 0.76 + 0.24 * (
            1 - foliage[:, 1].astype(np.float32) / 255
        )
        light = np.minimum(1, self.inner_light * transmission * pulse)
        if reveal < 1:
            height = self.canopy_y + self.bounds.y
            revealed = np.clip((height - cutoff + 3) / 15, 0, 1).astype(
                np.float32
            )
            gleam = np.maximum(0, 1 - np.abs(height - cutoff - 5) / 11)
            light = light * revealed + 0.24 * gleam
            foliage = foliage * (0.34 + 0.66 * revealed[:, None])
        light = (light * power)[:, None]
        pixels = pygame.surfarray.pixels3d(self.canopy)
        pixels[self.canopy_x, self.canopy_y] = (
            foliage + (self.light_tint - foliage) * light
        )
        del pixels  # Release the surface before blitting it.

        glow.draw(
            surface,
            (self.CENTER, 237),
            (19, 58, 46),
            116,
            0.26 + 0.44 * ignition,
        )
        for y, radius in ((149, 24), (187, 35), (225, 49), (268, 65)):
            glow.draw(
                surface,
                (self.CENTER, y),
                (117, 144, 132),
                radius,
                0.58 * pulse * power * ramp(y, cutoff - 3, cutoff + 12),
            )
        glow.draw(
            surface,
            (self.CENTER, 313),
            (99, 111, 96),
            93,
            0.63 * pulse * power,
        )
        pygame.draw.rect(surface, (67, 43, 31), (self.CENTER - 5, 283, 10, 34))
        for x in range(self.CENTER - 4, self.CENTER + 5, 3):
            pygame.draw.line(surface, (109, 68, 39), (x, 287), (x, 315))
        surface.blit(self.canopy, self.bounds.topleft)

        last = None
        for i, (x, y, z) in enumerate(self.garland):
            depth = z * cosine - x * sine
            if depth <= 0:
                last = None
                continue
            point = (
                round(self.CENTER + x * cosine + z * sine),
                round(y + depth * 0.08),
            )
            opacity = ramp(point[1], cutoff - 3, cutoff + 12)
            if opacity == 0:
                last = None
                continue
            if last is not None:
                ribbon = (
                    (111, 75, 32)
                    if opacity == 1
                    else tuple(int(c * opacity) for c in (111, 75, 32))
                )
                pygame.draw.line(surface, ribbon, last, point, 2)
            light = (0.55 + 0.3 * math.sin(i * 0.24 - t * 2) ** 2) * opacity
            bead = self.WHITE if i % 9 == 0 else GOLD
            surface.set_at(point, tuple(int(c * light) for c in bead))
            last = point

        self.draw_bulbs(surface, t, glow, sine, cosine, cutoff, power)

        for (x, y, z), ornament, color, phase in self.ornaments:
            depth = z * cosine - x * sine
            if depth <= 0:
                continue
            px, py = (
                round(self.CENTER + x * cosine + z * sine),
                round(y + depth * 0.08),
            )
            exposure = ramp(py, cutoff - 3, cutoff + 12) * min(1, depth / 5)
            if exposure == 0:
                continue
            ornament.set_alpha(round(255 * exposure))
            surface.blit(ornament, (px - 6, py - 7))
            if exposure > 0.8 and math.sin(t * 1.6 + phase) > 0.97:
                glow.draw(surface, (px, py), color, 5, 0.65)
                spark(surface, px - 1, py - 1, self.WHITE, 2)

        if ignition > 0:
            self.draw_star(surface, t, glow, cosine, ignition)

    def draw_bulbs(self, surface, t, glow, sine, cosine, cutoff, power):
        x, y, z = self.bulb_points
        phase, speed = self.bulb_flicker
        depth = z * cosine - x * sine
        px = np.rint(self.CENTER + x * cosine + z * sine).astype(int)
        py = np.rint(y + depth * 0.08).astype(int)
        visible = (depth > 0) & (py > cutoff - 3)
        wave_y = 310 - (t * 24) % 210
        wave = np.maximum(0, 1 - np.abs(y - wave_y) / 7) * 0.4
        twinkle = np.sin(t * speed + phase) ** 4
        brightness = np.where(
            self.white_bulbs, 0.42 + 0.58 * twinkle, 0.17 + 0.53 * twinkle
        )
        brightness = np.minimum(1, brightness + wave) * np.clip(
            depth / 4, 0, 1
        )
        if power < 1:
            brightness *= (0.48 + 0.52 * power) * np.clip(
                (py - cutoff + 3) / 15, 0, 1
            )

        self.lights.fill((0, 0, 0))
        for i in self.halo_bulbs[visible[self.halo_bulbs]]:
            point = (px[i], py[i])
            if self.white_bulbs[i]:
                glow.draw(
                    self.lights, point, self.WHITE, 6, brightness[i] * 0.78
                )
                if i % 11 == 0 and brightness[i] > 0.92:
                    spark(self.lights, *point, (181, 205, 201), 1)
            else:
                glow.draw(
                    self.lights,
                    point,
                    tuple(self.bulb_colors[i]),
                    4,
                    brightness[i] * 0.6,
                )
        cores = (self.bulb_colors[visible] * brightness[visible, None]).astype(
            np.uint8
        )
        pixels = pygame.surfarray.pixels3d(self.lights)
        np.maximum.at(pixels, (px[visible], py[visible]), cores)
        del pixels
        surface.blit(self.lights, (0, 0), special_flags=pygame.BLEND_RGB_ADD)

    def draw_star(self, surface, t, glow, cosine, ignition):
        x, y = self.CENTER, 110
        flare = ignition * (
            1 - ramp(t, self.STAR_TIME + 0.15, self.STAR_TIME + 0.9)
        )
        glow.draw(
            surface,
            (x, y),
            GOLD,
            37,
            (0.48 + 0.12 * math.sin(t * 2)) * ignition,
        )
        glow.draw(
            surface,
            (x, y),
            self.WHITE,
            23,
            (0.66 + 0.11 * math.sin(t * 2)) * ignition,
        )
        glow.draw(surface, (x, y), self.WHITE, 49, 0.65 * flare)
        ray = tuple(int(c * ignition) for c in (179, 164, 115))
        for i in range(8):
            angle = i * TAU / 8 + t * 0.07
            length = 17 + 4 * math.sin(t * 2 + i) + 12 * flare
            dx, dy = math.cos(angle), math.sin(angle)
            pygame.draw.line(
                surface,
                ray,
                (x + dx * 13, y + dy * 13),
                (x + dx * length, y + dy * length),
            )
        width = 0.44 + 0.56 * math.sqrt(0.04 + 0.96 * cosine**2)
        front = (1 + cosine) / 2
        face = (
            round(244 + 11 * front),
            round(184 + 34 * front),
            round(76 + 34 * front),
        )
        for dy, radius, color in [
            (0, 13, (190, 118, 39)),
            (-1, 11, face),
            (-2, 8, self.WHITE),
        ]:
            points = [
                (round(x + (px - x) * width), round(py))
                for px, py in star_points(x, y + dy, radius)
            ]
            pygame.draw.polygon(
                surface, tuple(int(c * ignition) for c in color), points
            )


class Snow:
    def __init__(self, rng):
        self.rng = rng
        self.layer = pygame.Surface((W, H)).convert()
        self.flakes = [
            [
                rng.uniform(0, W),
                rng.uniform(-24, H),
                rng.uniform(0.1, 1),
                rng.random() * TAU,
                0.0,
            ]
            for _ in range(880)
        ]

    def update(self, dt, t, wind):
        for flake in self.flakes:
            x, y, depth, phase, _ = flake
            eddy = math.sin(t * 1.7 + phase + y * 0.026)
            vx = wind * (0.29 + 0.72 * depth) + eddy * (5 + 10 * depth)
            vy = 11 + 42 * depth**2 + 4 * math.sin(t * 1.2 + phase)
            flake[0] = (x + vx * dt + 8) % (W + 16) - 8
            flake[1] = y + vy * dt
            flake[4] = vx
            if flake[1] > H + 5:
                flake[0] = self.rng.uniform(0, W)
                flake[1] = -self.rng.uniform(5, 24)

    def draw(self, surface, t, glow):
        layer = self.layer
        layer.fill((0, 0, 0))
        for x, y, depth, phase, vx in self.flakes:
            if not (0 <= x < W and 0 <= y < H):
                continue
            position = px, py = int(x), int(y)
            light = int(31 + 149 * depth**1.5)
            if depth > 0.56 and abs(vx) > 28:
                trail_end = (px - round(vx * 0.052), py - 2)
                pygame.draw.line(
                    layer,
                    (light // 4, light // 3, light // 2),
                    trail_end,
                    position,
                )
            if depth > 0.94:
                shimmer = 0.5 + 0.5 * math.sin(t * 4 + phase)
                glow.draw(
                    layer, position, (90, 157, 211), 6, 0.37 + 0.36 * shimmer
                )
                if shimmer > 0.8:
                    spark(layer, *position, (123, 181, 213), 2)
                    continue
                light += int(55 * shimmer)
            elif depth > 0.81:
                glow.draw(layer, position, (66, 117, 170), 4, 0.35)
            layer.set_at(
                position, (int(light * 0.8), int(light * 0.93), light)
            )
        surface.blit(layer, (0, 0), special_flags=pygame.BLEND_RGB_ADD)


class FallingStars:
    """Small starbursts drift down at two depths between the snowflakes."""

    def __init__(self, rng):
        self.rng = rng
        self.elapsed = 0
        self.wind = 0
        self.stars = []
        self.layer = pygame.Surface((W, H)).convert()
        for i in range(92):
            near = i % 5 == 0
            speed = rng.uniform(52, 81) if near else rng.uniform(27, 49)
            tail = rng.uniform(9, 17) if near else rng.uniform(4, 9)
            self.stars.append(
                [
                    rng.uniform(0, W),
                    rng.uniform(-48, H - 16),
                    speed,
                    tail,
                    rng.random() * TAU,
                    near,
                    i % 9 == 0,
                ]
            )

    def horizontal_speed(self, speed, phase, near):
        return (
            0.22 * speed
            + self.wind * (0.96 if near else 0.66)
            + 11 * math.sin(self.elapsed * 1.55 + phase)
        )

    def update(self, dt, wind):
        self.elapsed += dt
        self.wind = wind
        for star in self.stars:
            x, y, speed, _, phase, near, _ = star
            vx = self.horizontal_speed(speed, phase, near)
            star[0] = (x + vx * dt + 12) % (W + 24) - 12
            star[1] = y + speed * dt
            if star[1] > H + 4:
                star[0] = self.rng.uniform(0, W)
                star[1] = -self.rng.uniform(8, 42)

    def draw(self, surface, glow):
        layer = self.layer
        layer.fill((0, 0, 0))
        for x, y, speed, tail, phase, near, warm in self.stars:
            if not (-2 <= x < W + 2 and 0 <= y < H):
                continue
            fade = min(1, (H - y) / 34)
            shimmer = (0.5 + 0.5 * math.sin(self.elapsed * 5 + phase)) ** 3
            strength = (0.51 + 0.49 * shimmer) * fade
            color = (255, 231, 182) if warm else (211, 241, 255)
            tint = (157, 116, 64) if warm else (93, 166, 217)
            head = round(x), round(y)
            drift = self.horizontal_speed(speed, phase, near) * tail / speed
            pygame.draw.line(
                layer,
                tuple(round(c * strength * 0.30) for c in tint),
                (round(x - drift), round(y - tail)),
                (round(x - drift * 0.53), round(y - tail * 0.53)),
            )
            pygame.draw.line(
                layer,
                tuple(round(c * strength * 0.62) for c in tint),
                (round(x - drift * 0.39), round(y - tail * 0.39)),
                head,
            )
            glow.draw(layer, head, tint, 6 if near else 4, strength * 0.72)
            if near and strength > 0.65:
                px, py = head
                arms = tuple(round(c * strength * 0.78) for c in color)
                width = 2 if strength > 0.88 else 1
                pygame.draw.line(
                    layer, arms, (px - width, py), (px + width, py)
                )
                pygame.draw.line(
                    layer, arms, (px, py - width), (px, py + width)
                )
            pygame.draw.line(
                layer, tuple(round(c * strength) for c in color), head, head
            )
        surface.blit(layer, (0, 0), special_flags=pygame.BLEND_RGB_ADD)


class Fireworks:
    """Pixel shells with white centers, colored beads, and falling embers."""

    COLORS = (
        (255, 220, 0),
        (255, 255, 120),
        (255, 255, 240),
        (255, 30, 30),
        (255, 100, 30),
        (30, 120, 255),
        (30, 220, 255),
        (30, 255, 80),
    )
    SHELLS = (
        (0, 1, 2),
        (3, 4, 2),
        (5, 6, 2),
        (7, 2, 1),
        (0, 3, 5),
        (7, 0, 2),
        (3, 5, 7),
        (0, 1, 2),
        (0, 3, 5, 7, 2),
    )
    ADD = pygame.BLEND_RGB_ADD
    FLASH_TIME = 0.42
    SECONDARY_FLASH_TIME = 0.18

    def __init__(self, rng, start_at):
        self.rng = rng
        self.layer = pygame.Surface((W, H)).convert()
        self.tiles = tuple(self.spark_tiles(color) for color in self.COLORS)
        self.flash_ring = tuple(
            (math.cos(i * TAU / 24), math.sin(i * TAU / 24)) for i in range(24)
        )
        self.rockets = []
        self.particles = []
        self.pending = []
        self.flashes = []
        self.next_launch = start_at
        self.count = 0
        self.exploded = False

    @staticmethod
    def spark_tiles(color):
        """Cache pixel dots and the brighter heads with a stepped, square halo."""
        dots, heads = [], []
        for level in range(9):
            power = level / 8
            dot = pygame.Surface((1, 1)).convert()
            dot.fill(tuple(round(c * power) for c in color))
            dots.append(dot)
            head = pygame.Surface((5, 5)).convert()
            head.fill((0, 0, 0))
            pygame.draw.rect(
                head,
                tuple(round(c * power * 0.11) for c in color),
                (0, 1, 5, 3),
            )
            pygame.draw.rect(
                head,
                tuple(round(c * power * 0.11) for c in color),
                (1, 0, 3, 5),
            )
            pygame.draw.rect(
                head,
                tuple(round(c * power * 0.35) for c in color),
                (1, 1, 3, 3),
            )
            head.set_at(
                (2, 2),
                tuple(round((c * 0.72 + 255 * 0.28) * power) for c in color),
            )
            heads.append(head)
        return dots, heads

    def burst(self, x, y, pattern, small=False):
        self.exploded = True
        colors = self.SHELLS[pattern]
        flash_time = self.SECONDARY_FLASH_TIME if small else self.FLASH_TIME
        self.flashes.append([x, y, flash_time, colors[0], small])
        rays = 15 if small else (55 if pattern == 8 else 36)
        beads = 2 if small else (7 if pattern == 8 else 5)
        rotation = self.rng.random() * TAU
        for ray in range(rays):
            angle = (
                rotation + ray * TAU / rays + self.rng.uniform(-0.026, 0.026)
            )
            speed = self.rng.uniform(44, 64)
            if pattern == 0:
                speed = self.rng.uniform(54, 62)
            elif pattern == 2:
                speed *= 0.61 + 0.39 * (0.5 + 0.5 * math.cos(angle * 5))
            elif pattern == 3:
                speed *= 0.8
            elif pattern == 6:
                speed *= 0.68
            elif pattern == 8:
                speed *= 1.25
            if small:
                speed *= 0.36
            for bead in range(beads):
                strand = (
                    speed * (1 - 0.116 * bead) * self.rng.uniform(0.95, 1.05)
                )
                direction = angle + self.rng.uniform(-0.031, 0.031)
                life = self.rng.uniform(1.9, 2.8)
                if pattern == 3:
                    life += self.rng.uniform(0.75, 1.45)
                elif small:
                    life *= 0.52
                hue = (
                    colors[ray % len(colors)]
                    if bead < 3
                    else colors[(ray + bead) % len(colors)]
                )
                if bead == 0 and hue < 3:
                    life += 0.3
                self.particles.append(
                    [
                        x,
                        y,
                        math.cos(direction) * strand,
                        math.sin(direction) * strand,
                        life,
                        life,
                        hue,
                        pattern,
                        bead == 0,
                        self.rng.random() * TAU,
                    ]
                )
        if not small:
            for j in range(3):
                angle = rotation + j * TAU / 3
                self.pending.append(
                    [
                        self.rng.uniform(0.48, 0.96),
                        x + math.cos(angle) * 26,
                        y + math.sin(angle) * 26,
                        6,
                    ]
                )
            if pattern == 4:
                self.pending.append([0.34, x, y, 5])

    def launch(self, pattern, left, speed):
        x = self.rng.uniform(75, 185) if left else self.rng.uniform(418, 464)
        self.rockets.append(
            [
                x,
                350,
                self.rng.uniform(-5, 5),
                -speed,
                self.rng.uniform(75, 136),
                pattern,
            ]
        )

    def update(self, dt, t):
        if t >= self.next_launch:
            pattern = self.count % 9
            left = self.count % 2 == 0
            self.count += 1
            self.launch(pattern, left, self.rng.uniform(145, 171))
            self.next_launch = t + (
                self.rng.uniform(0.25, 0.45)
                if pattern in (6, 7)
                else self.rng.uniform(1, 1.45)
            )
            if pattern == 8:
                self.launch(
                    self.count // 9 % 2, not left, self.rng.uniform(116, 126)
                )
                self.next_launch += 0.42
        for r in self.rockets[:]:
            r[0] += r[2] * dt
            r[1] += r[3] * dt
            if r[1] <= r[4]:
                self.rockets.remove(r)
                self.burst(r[0], r[1], r[5])
        for b in self.pending[:]:
            b[0] -= dt
            if b[0] <= 0:
                self.pending.remove(b)
                self.burst(b[1], b[2], b[3], True)
        drag = math.exp(-0.78 * dt)
        for p in self.particles:
            p[0] += p[2] * dt
            p[1] += p[3] * dt
            p[2] *= drag
            p[3] = p[3] * drag + (21 if p[7] == 3 else 13) * dt
            p[4] -= dt
        self.particles = [p for p in self.particles if p[4] > 0][-5500:]
        for f in self.flashes:
            f[2] -= dt
        self.flashes = [f for f in self.flashes if f[2] > 0][-16:]

    def draw_flashes(self, layer, glow):
        for x, y, life, hue, small in self.flashes:
            color = self.COLORS[hue]
            if small:
                power = life / self.SECONDARY_FLASH_TIME
                glow.draw(layer, (x, y), color, 28, power * 0.85)
                glow.draw(layer, (x, y), (255, 255, 255), 13, power)
                if power > 0.52:
                    spark(layer, x, y, color, 2)
                continue

            phase = 1 - life / self.FLASH_TIME
            wash = (1 - phase) ** 1.65
            heat = 1 - ramp(phase, 0.045, 0.52)
            glow.draw(layer, (x, y), color, 120, 0.72 * wash)
            glow.draw(layer, (x, y), color, 70, 1.0 * wash)
            glow.draw(layer, (x, y), (255, 255, 255), 42, heat)
            if heat > 0.08:
                px, py = round(x), round(y)
                reach = round(7 + 13 * heat)
                ray_color = tuple(round(c * heat) for c in (255, 238, 203))
                core_color = tuple(round(c * heat) for c in (255, 255, 244))
                pygame.draw.line(
                    layer, ray_color, (px - reach, py), (px + reach, py), 2
                )
                pygame.draw.line(
                    layer, ray_color, (px, py - reach), (px, py + reach), 2
                )
                width = round(2 + 4 * heat)
                pygame.draw.rect(
                    layer,
                    core_color,
                    (px - width // 2, py - width // 2, width, width),
                )

            ring_strength = ramp(phase, 0.025, 0.2) * (
                1 - ramp(phase, 0.34, 0.88)
            )
            if ring_strength > 0.08:
                radius = 9 + 65 * phase
                for i, (dx, dy) in enumerate(self.flash_ring):
                    if i % 7 == 4:
                        continue
                    variation = 1 + (i % 5 - 2) * 0.048
                    color_strength = ring_strength * (0.62 + 0.13 * (i % 3))
                    rim = tuple(
                        round((c * 0.65 + 255 * 0.35) * color_strength)
                        for c in color
                    )
                    px = round(x + dx * radius * variation)
                    py = round(y + dy * radius * variation)
                    pygame.draw.rect(
                        layer, rim, (px, py, 2 if i % 3 == 0 else 1, 2)
                    )

    def draw(self, surface, glow):
        layer = self.layer
        layer.fill((0, 0, 0))
        self.draw_flashes(layer, glow)
        for x, y, vx, vy, _, _ in self.rockets:
            for i in range(1, 10):
                tail = round(x - vx * i * 0.018), round(y - vy * i * 0.018)
                layer.blit(
                    self.tiles[0][0][8 - i // 2], tail, special_flags=self.ADD
                )
            glow.draw(layer, (x, y), (255, 214, 155), 6, 0.9)
            spark(layer, x, y, (255, 233, 198), 1)

        beads = []
        for (
            x,
            y,
            vx,
            vy,
            life,
            full,
            hue,
            pattern,
            leading,
            phase,
        ) in self.particles:
            decay = 0.54 if leading and hue < 3 else 0.69
            level = round(
                8
                * (life / full) ** decay
                * (0.82 + 0.18 * math.sin(life * 19 + phase) ** 2)
            )
            if not level or not (-2 <= x < W + 2 and -2 <= y < H + 2):
                continue
            px, py = round(x), round(y)
            dots, heads = self.tiles[hue]
            if leading:
                beads.append((heads[level], (px - 2, py - 2), None, self.ADD))
                if level >= 4:
                    spacing = 0.14 if pattern in (3, 7) else 0.10
                    trail = round(x - vx * spacing), round(y - vy * spacing)
                    beads.append((dots[level // 2], trail, None, self.ADD))
            else:
                beads.append((dots[level], (px, py), None, self.ADD))
        layer.blits(beads, doreturn=False)
        surface.blit(layer, (0, 0), special_flags=self.ADD)


class Gift:
    BUILD_TIME = 0.36
    BOX_TIME = 0.205
    WRAP_TIME = 0.286

    def __init__(self, x, base, width, height, color, ribbon, rng):
        self.position = (x - 7, base - height - 7)
        size = (width + 14, height + 14)
        self.box = pygame.Surface(size, pygame.SRCALPHA).convert_alpha()
        self.shadow = self.box.copy()
        self.bow = self.box.copy()
        self.body = pygame.Rect(7, 7, width, height)
        self.ribbon = ribbon
        self.bow_center = (self.body.centerx, 5)

        pygame.draw.ellipse(
            self.shadow, (4, 13, 24, 130), (0, height + 5, width + 14, 8)
        )
        pygame.draw.rect(self.box, color, self.body)
        shade = tuple(int(c * 0.63) for c in color)
        pygame.draw.rect(self.box, shade, (width + 2, 9, 5, height - 2))
        fleck = tuple(min(255, int(c * 1.35)) for c in color)
        for yy in range(12, height + 6, 5):
            for xx in range(10, width + 2, 6):
                self.box.set_at((xx, yy), fleck)
        pygame.draw.line(
            self.box,
            tuple(min(255, int(c * 1.5)) for c in color),
            (7, 7),
            (7, height + 6),
        )
        pygame.draw.rect(
            self.box,
            tuple(min(255, int(c * 1.2)) for c in color),
            (6, 7, width + 2, 4),
        )
        center = self.body.centerx
        for left in (center - 10, center):
            pygame.draw.ellipse(self.bow, ribbon, (left, 1, 10, 6), 1)
        pygame.draw.line(self.bow, (255, 235, 175), (center, 4), (center, 7))

        self.finished = self.shadow.copy()
        self.finished.blit(self.box, (0, 0))
        self.draw_ribbon(self.finished, (0, 0), 1)
        self.finished.blit(self.bow, (0, 0))

        self.tiles = []
        tile_bounds = self.body.inflate(2, 0)
        for py in range(tile_bounds.top, tile_bounds.bottom, 4):
            for px in range(tile_bounds.left, tile_bounds.right, 4):
                area = pygame.Rect(px, py, 4, 4).clip(tile_bounds)
                if py >= self.body.top + 4 and not area.colliderect(self.body):
                    continue
                sample_x = max(self.body.left, min(px, self.body.right - 1))
                sample = self.box.get_at((sample_x, py))
                glint = tuple(round(c * 0.62 + 93) for c in sample[:3])
                finish = (
                    0.46
                    + 0.51 * (self.body.bottom - py) / height
                    + rng.uniform(-0.025, 0.025)
                )
                start = max(0, finish - 0.50 - rng.uniform(0.04, 0.20))
                scatter = (rng.uniform(-24, 24), rng.uniform(-27, 12))
                self.tiles.append((area, glint, start, finish, scatter))

    def draw_ribbon(self, surface, position, progress):
        x, y = position
        along = ramp(progress, 0, 0.83)
        across = ramp(progress, 0.18, 1)
        height = round(self.body.height * along)
        width = round(self.body.width * across)
        pygame.draw.rect(
            surface,
            self.ribbon,
            (
                x + self.body.centerx - 2,
                y + self.body.bottom - height,
                4,
                height,
            ),
        )
        pygame.draw.rect(
            surface,
            self.ribbon,
            (
                x + self.body.centerx - width // 2,
                y + self.body.centery,
                width,
                2,
            ),
        )

    def draw(self, surface, age, glow):
        x, y = self.position
        if age >= self.BUILD_TIME:
            surface.blit(self.finished, self.position)
        else:
            self.shadow.set_alpha(round(255 * ramp(age, 0.06, self.BOX_TIME)))
            surface.blit(self.shadow, self.position)
            if age < self.BOX_TIME:
                self.draw_tiles(surface, age / self.BOX_TIME, glow)
            else:
                surface.blit(self.box, self.position)
                wrap = ramp(age, self.BOX_TIME, self.WRAP_TIME)
                self.draw_ribbon(surface, self.position, wrap)
                loops = ramp(age, self.WRAP_TIME, self.BUILD_TIME)
                if loops > 0:
                    span = round(11 * loops)
                    area = pygame.Rect(
                        self.bow_center[0] - span, 0, span * 2 + 1, 8
                    )
                    surface.blit(self.bow, (x + area.x, y), area)

        shine = ramp(age, self.BUILD_TIME - 0.025, self.BUILD_TIME + 0.035)
        shine *= 1 - ramp(age, self.BUILD_TIME + 0.055, self.BUILD_TIME + 0.23)
        if shine > 0:
            bow = (x + self.bow_center[0], y + self.bow_center[1])
            glow.draw(surface, bow, (255, 242, 211), 12, 0.74 * shine)
            if shine > 0.65:
                spark(surface, *bow, (192, 166, 103), 2)

    def draw_tiles(self, surface, phase, glow):
        x, y = self.position
        for i, (area, glint, start, finish, (dx, dy)) in enumerate(self.tiles):
            if phase < start:
                continue
            if phase >= finish:
                surface.blit(self.box, (x + area.x, y + area.y), area)
                continue
            progress = ramp(phase, start, finish)
            remaining = 1 - progress
            drift = math.sin(math.pi * progress)
            px = round(x + area.centerx + dx * remaining + 4 * drift)
            py = round(y + area.centery + dy * remaining - 7 * drift)
            size = 3 if i % 5 == 0 else 2
            pygame.draw.rect(surface, glint, (px, py, size, size))
            if i % 9 == 0:
                glow.draw(surface, (px, py), glint, 5, 0.65)


def make_gifts():
    specs = [
        (153, 316, 32, 27, (125, 71, 27), (255, 220, 143)),
        (455, 318, 38, 30, (28, 66, 133), (196, 221, 242)),
        (246, 321, 35, 31, (145, 33, 56), GOLD),
        (357, 329, 44, 38, (151, 35, 54), GOLD),
        (179, 328, 35, 31, (153, 40, 68), (255, 219, 207)),
        (429, 328, 27, 25, (19, 106, 77), (246, 213, 125)),
        (218, 333, 25, 22, (34, 76, 127), (204, 225, 239)),
        (397, 335, 31, 25, (32, 73, 132), (196, 220, 235)),
        (276, 332, 33, 24, (20, 100, 74), (213, 231, 213)),
        (330, 339, 25, 20, (23, 103, 77), (224, 235, 221)),
        (197, 345, 27, 17, (157, 89, 29), (255, 230, 177)),
        (451, 345, 27, 20, (119, 53, 112), (248, 225, 234)),
    ]
    rng = random.Random(241225)
    return [Gift(*spec, rng) for spec in specs]


class Magic:
    def __init__(self, rng):
        self.motes = [
            (rng.random(), rng.random() * TAU, rng.uniform(0.5, 1.5))
            for _ in range(150)
        ]
        self.reflection = pygame.Surface((150, 48)).convert()

    def reflect(self, surface, t, strength):
        if t < 14:
            return
        self.reflection.fill((0, 0, 0))
        a = ramp(t, 14, 18) * strength
        for i in range(42):
            width = int((1 - i / 47) * 48)
            x = 75 + math.sin(i * 2.3 + t * 0.2) * width * 0.35
            color = (
                int((8 + 7 * math.sin(t + i) ** 2) * a),
                int((20 + 12 * math.sin(t + i * 0.8) ** 2) * a),
                int(13 * a),
            )
            pygame.draw.line(
                self.reflection,
                color,
                (x - width * 0.3, i),
                (x + width * 0.3, i),
            )
        surface.blit(
            self.reflection, (245, 312), special_flags=pygame.BLEND_RGB_ADD
        )

    def draw(self, surface, t, glow):
        if t < 14:
            return
        a = ramp(t, 14, 19)
        for i, (offset, phase, speed) in enumerate(self.motes):
            u = (offset + t * 0.035 * speed) % 1
            y = 320 - u * 209
            x = 320 + math.sin(t * 0.9 + phase + u * 13) * (10 + (1 - u) * 95)
            power = (
                math.sin(math.pi * u)
                * (0.3 + 0.3 * math.sin(t * 2 + phase) ** 2)
                * a
            )
            glow.draw(
                surface, (x, y), GOLD if i % 4 else (85, 187, 218), 3, power
            )
            if i % 17 == 0 and power > 0.3:
                spark(surface, x, y, (209, 190, 113), 1)
        for i, (x, y) in enumerate(
            [
                (264, 300),
                (291, 322),
                (379, 300),
                (412, 323),
                (230, 325),
                (343, 327),
            ]
        ):
            pulse = max(0, math.sin(t * 2 + i)) ** 8 * a
            glow.draw(surface, (x, y), GOLD, 8, pulse * 0.5)
            if pulse > 0.65:
                spark(surface, x, y, (255, 226, 148), 2)
            u = (t * 0.28 + i * 0.173) % 1
            glow.draw(
                surface,
                (x + math.sin(u * 7 + i) * 5, y - u * 19),
                GOLD,
                3,
                (1 - u) * 0.5 * a,
            )


class Audio:
    """Optional original bell motif synthesized locally; no downloaded assets."""

    def __init__(self, enabled):
        self.muted = not enabled
        self.sound = None
        try:
            pygame.mixer.init(frequency=22050, size=-16, channels=2)
            rate = 22050
            wave = np.zeros(rate * 16, dtype=np.float32)
            notes = [
                72,
                76,
                79,
                83,
                81,
                79,
                76,
                74,
                72,
                76,
                79,
                84,
                83,
                79,
                74,
                76,
            ]
            for i, note in enumerate(notes):
                tt = np.arange(rate * 2) / rate
                freq = 440 * 2 ** ((note - 69) / 12)
                bell = (
                    (
                        np.sin(TAU * freq * tt)
                        + 0.3 * np.sin(TAU * freq * 2.01 * tt)
                    )
                    * np.exp(-tt * 3)
                    * 0.075
                )
                start = int(i * 0.85 * rate)
                length = min(len(bell), len(wave) - start)
                wave[start : start + length] += bell[:length]
            stereo = np.repeat(
                (wave * 32767).astype(np.int16)[:, None], 2, axis=1
            )
            self.sound = pygame.sndarray.make_sound(stereo)
            self.sound.play(loops=-1)
            self.sound.set_volume(0 if self.muted else 0.65)
        except pygame.error:
            pass

    def toggle(self):
        self.muted = not self.muted
        if self.sound:
            self.sound.set_volume(0 if self.muted else 0.65)


class PixelDisplay:
    """Resolve the scene to an illuminated pixel grid with one dark row per cell."""

    def __init__(self, canvas):
        self.cells = pygame.Surface(PIXEL_SIZE, 0, canvas)
        self.peaks = np.empty((*PIXEL_SIZE, 3), dtype=np.uint8)
        self.highlight_levels = np.maximum(
            0, (np.arange(256) - 38) * 1.06
        ).astype(np.uint8)
        self.frame = None
        self.raster = None

    def resize(self, size):
        self.frame = pygame.Surface(size, 0, self.cells)
        width, height = size
        cell_width, cell_height = PIXEL_SIZE
        columns = np.ones(width)
        rows = np.ones(height)
        if width >= 2 * cell_width:
            x_phase = (np.arange(width) * cell_width) % width
            columns[x_phase >= width - cell_width] = 0.89
        if height >= 2 * cell_height:
            y_phase = (np.arange(height) * cell_height) % height
            rows[y_phase >= height - cell_height] = 0.68
        levels = np.rint(255 * columns[:, None] * rows).astype(np.uint8)
        self.raster = pygame.surfarray.make_surface(
            np.repeat(levels[..., None], 3, axis=2)
        ).convert(self.frame)

    def draw(self, canvas, size):
        if self.frame is None or self.frame.get_size() != size:
            self.resize(size)
        pygame.transform.smoothscale(canvas, PIXEL_SIZE, self.cells)

        # Preserve bright stars and embers that only cover one of the four source pixels.
        source = pygame.surfarray.pixels3d(canvas)
        np.maximum(source[::2, ::2], source[1::2, ::2], out=self.peaks)
        np.maximum(self.peaks, source[::2, 1::2], out=self.peaks)
        np.maximum(self.peaks, source[1::2, 1::2], out=self.peaks)
        del source
        cells = pygame.surfarray.pixels3d(self.cells)
        np.maximum(cells, self.highlight_levels[self.peaks], out=cells)
        del cells

        pygame.transform.scale(self.cells, size, self.frame)
        self.frame.blit(
            self.raster, (0, 0), special_flags=pygame.BLEND_RGB_MULT
        )
        return self.frame


class ChristmasApp:
    GIFT_START = 0.48

    def __init__(self, args):
        pygame.mixer.pre_init(frequency=22050, size=-16, channels=2)
        pygame.init()
        pygame.display.set_caption(
            "A Christmas Wish • A procedural winter night"
        )
        self.screen = pygame.display.set_mode(WINDOW, pygame.RESIZABLE)
        self.canvas = pygame.Surface((W, H))
        self.pixel_display = PixelDisplay(self.canvas)
        self.glow = Glow()
        self.args = args
        self.audio = Audio(args.music)
        self.fullscreen = False
        self.window_size = WINDOW
        self.reset()

    def reset(self):
        rng = random.Random(2512)
        self.landscape = Landscape(rng, self.glow)
        self.tree = Tree(rng)
        self.snow = Snow(random.Random(251225))
        self.gifts = make_gifts()
        self.fireworks = Fireworks(
            rng, self.GIFT_START + len(self.gifts) * Gift.BUILD_TIME + 0.1
        )
        self.magic = Magic(rng)
        self.falling_stars = FallingStars(random.Random(26312))
        self.t = 0

    def update(self, dt):
        self.t += dt
        wind = (
            7
            + 82 * math.sin(self.t * 1.38 + 0.4) ** 3
            + 30 * math.sin(self.t * 0.53 + 2.2)
        )
        self.snow.update(dt, self.t, wind)
        self.falling_stars.update(dt, wind)
        self.fireworks.update(dt, self.t)

    def render(self):
        s, t = self.canvas, self.t
        scene_time = (
            t + 30
        )  # Start the background and snow at full brightness.
        self.landscape.draw(s, scene_time, self.glow)
        self.fireworks.draw(s, self.glow)
        self.magic.reflect(
            s,
            scene_time,
            ramp(t, self.tree.STAR_TIME, self.tree.STAR_TIME + 0.4),
        )
        self.tree.draw(s, t, self.glow)
        self.draw_gifts()
        if t > 3:
            self.magic.draw(s, scene_time, self.glow)
        self.snow.draw(s, t, self.glow)
        self.falling_stars.draw(s, self.glow)

    def draw_gifts(self):
        for i, gift in enumerate(self.gifts):
            age = self.t - (self.GIFT_START + i * Gift.BUILD_TIME)
            if age <= 0:
                break
            gift.draw(self.canvas, age, self.glow)

    def pixel_frame(self, size):
        return self.pixel_display.draw(self.canvas, size)

    def run(self):
        clock = pygame.time.Clock()
        running = True
        if self.args.snapshot:
            # Advance real physics with fixed steps for reproducible preview frames.
            for _ in range(int(self.args.at * 60)):
                self.update(1 / 60)
            self.render()
            pygame.image.save(self.pixel_frame(WINDOW), self.args.snapshot)
            pygame.quit()
            return
        while running:
            dt = min(clock.tick(60) / 1000, 0.05)
            for event in pygame.event.get():
                if event.type == pygame.QUIT:
                    running = False
                elif event.type == pygame.KEYDOWN:
                    if event.key == pygame.K_ESCAPE:
                        running = False
                    elif event.key == pygame.K_r:
                        self.reset()
                    elif event.key == pygame.K_m:
                        self.audio.toggle()
                    elif event.key == pygame.K_f:
                        self.fullscreen = not self.fullscreen
                        if self.fullscreen:
                            self.window_size = self.screen.get_size()
                        self.screen = pygame.display.set_mode(
                            (0, 0) if self.fullscreen else self.window_size,
                            pygame.FULLSCREEN
                            if self.fullscreen
                            else pygame.RESIZABLE,
                        )
            self.update(dt)
            self.render()
            sw, sh = self.screen.get_size()
            scale = min(sw / W, sh / H)
            size = (max(1, int(W * scale)), max(1, int(H * scale)))
            self.screen.fill((0, 0, 0))
            frame = self.pixel_frame(size)
            self.screen.blit(frame, ((sw - size[0]) // 2, (sh - size[1]) // 2))
            pygame.display.flip()
        pygame.quit()


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument(
        "--music",
        action="store_true",
        help="Enable the original synthesized bell soundtrack",
    )
    parser.add_argument(
        "--snapshot", type=str, help="Render a preview PNG and exit"
    )
    parser.add_argument(
        "--at", type=float, default=9, help="Preview time in seconds"
    )
    parser.add_argument(
        "--headless",
        action="store_true",
        help="Use SDL dummy drivers for preview rendering",
    )
    args = parser.parse_args()
    if args.headless:
        os.environ["SDL_VIDEODRIVER"] = "dummy"
        os.environ["SDL_AUDIODRIVER"] = "dummy"
    ChristmasApp(args).run()


if __name__ == "__main__":
    main()
