# import pygame
# import cv2
# import numpy as np

# # ---------- SETTINGS ----------
# # VIDEO = "video.mp4"     # keep the video next to this file
# PHOTO = "photo.jpg"
# COLS = 110                   # ascii characters per row
# FONT_SIZE = 11
# BG = (5, 5, 20)              # dark navy background
# INK = (240, 220, 205)        # warm skin-tone characters
# INTRO = 5.0                  # seconds for the "draw-in" effect
# RAMP = " .:-=+*#%@"          # dark -> bright
# HIDE_BLACKOUTS = True        # hold last frame during black flashes
# # -------------------------------


# def find_box(path):
#     cap = cv2.VideoCapture(path)

#     if not cap.isOpened():
#         raise RuntimeError(f"Cannot open video: {path}")

#     y0 = x0 = 10**9
#     y1 = x1 = 0
#     n = 0

#     while True:
#         ok, f = cap.read()

#         if not ok:
#             break

#         if n % 20 == 0:
#             g = cv2.cvtColor(f, cv2.COLOR_BGR2GRAY)
#             ys, xs = np.where(g > 12)

#             if len(ys):
#                 y0, y1 = min(y0, ys.min()), max(y1, ys.max())
#                 x0, x1 = min(x0, xs.min()), max(x1, xs.max())

#         n += 1

#     cap.release()

#     if n == 0:
#         raise RuntimeError("Video contains no readable frames.")

#     if y0 == 10**9:
#         raise RuntimeError("No visible content detected in video.")

#     return y0, y1 + 1, x0, x1 + 1


# # def load_frames(path):
#     y0, y1, x0, x1 = find_box(path)
#     rows = int(COLS * (y1 - y0) / (x1 - x0) * 0.5)
#     cap = cv2.VideoCapture(path)
#     fps = cap.get(cv2.CAP_PROP_FPS) or 30
#     raw, bright = [], []
#     while True:
#         ok, f = cap.read()
#         if not ok:
#             break
#         g = cv2.cvtColor(f[y0:y1, x0:x1], cv2.COLOR_BGR2GRAY)
#         bright.append(g.mean())
#         small = cv2.resize(g, (COLS, rows), interpolation=cv2.INTER_AREA)
#         raw.append(small.astype(np.float32))

#     # one fixed contrast range for the whole video (no per-frame boost)
#     dark = np.array(bright) < np.median(bright) * 0.4
#     good = np.stack([r for r, d in zip(raw, dark) if not d])
#     lo, hi = np.percentile(good, 2), np.percentile(good, 98)

#     frames, last = [], None
#     for g, is_dark in zip(raw, dark):
#         if HIDE_BLACKOUTS and is_dark and last is not None:
#             frames.append(last)
#             continue
#         g = np.clip((g - lo) / max(hi - lo, 1), 0, 1)
#         last = (g * (len(RAMP) - 1)).astype(int).tolist()
#         frames.append(last)
#     return frames, fps, rows



# def find_box(path):
#     img = cv2.imread(path)

#     if img is None:
#         raise RuntimeError(
#             f"Cannot open image: {path}. Check the filename and folder."
#         )

#     h, w = img.shape[:2]
#     return 0, h, 0, w


# def load_frames(path):
#     img = cv2.imread(path)

#     if img is None:
#         raise RuntimeError(
#             f"Cannot open image: {path}. Check the filename and folder."
#         )

#     gray = cv2.cvtColor(img, cv2.COLOR_BGR2GRAY)

#     y0, y1, x0, x1 = find_box(path)
#     gray = gray[y0:y1, x0:x1]

#     h, w = gray.shape
#     new_width = COLS
#     new_height = max(1, int(h * new_width / w * 0.45))

#     gray = cv2.resize(gray, (new_width, new_height))

#     return [gray], 1, new_height


# def main():
#     pygame.init()
#     frames, fps, rows = load_frames(PHOTO)
#     font = pygame.font.SysFont("consolas,menlo,dejavusansmono", FONT_SIZE)
#     cw, ch = font.size("M")[0], font.get_linesize()
#     screen = pygame.display.set_mode((COLS * cw, rows * ch))
#     pygame.display.set_caption("ASCII Eyes")
#     glyphs = [font.render(c, True, INK) for c in RAMP]

#     # every cell gets a random moment when it "appears"
#     appear = np.random.default_rng(7).random((rows, COLS)).tolist()
#     clock = pygame.time.Clock()
#     start = pygame.time.get_ticks()
#     running = True

#     while running:
#         for e in pygame.event.get():
#             if e.type == pygame.QUIT:
#                 running = False
#             if e.type == pygame.KEYDOWN and e.key == pygame.K_ESCAPE:
#                 running = False

#         t = (pygame.time.get_ticks() - start) / 1000
#         reveal = min(1.0, t / INTRO)
#         grid = frames[int(t * fps) % len(frames)]

#         screen.fill(BG)
#         for r in range(rows):
#             for c in range(COLS):
#                 k = grid[r][c]
#                 if k and appear[r][c] <= reveal:
#                     screen.blit(glyphs[k], (c * cw, r * ch))
#         pygame.display.flip()
#         clock.tick(fps)

#     pygame.quit()


# if __name__ == "__main__":
#     main()



import pygame
import cv2
import numpy as np

# ---------- SETTINGS ----------
PHOTO = "photo.jpg"

COLS = 110
FONT_SIZE = 11

BG = (5, 5, 20)
INK = (240, 220, 205)

INTRO = 5.0
RAMP = " .:-=+*#%@"
# ------------------------------


def load_frames(path):
    # Read photo
    img = cv2.imread(path)

    if img is None:
        raise RuntimeError(
            f"Cannot open image: {path}. Check filename and location."
        )

    # Convert to grayscale
    gray = cv2.cvtColor(img, cv2.COLOR_BGR2GRAY)

    # Resize while maintaining aspect ratio
    h, w = gray.shape

    rows = max(1, int(COLS * h / w * 0.45))

    small = cv2.resize(
        gray,
        (COLS, rows),
        interpolation=cv2.INTER_AREA
    )

    # Improve contrast
    lo, hi = np.percentile(small, [2, 98])

    if hi <= lo:
        hi = lo + 1

    normalized = np.clip(
        (small.astype(np.float32) - lo) / (hi - lo),
        0,
        1
    )

    # Convert brightness to valid ASCII character indexes
    grid = (
        normalized * (len(RAMP) - 1)
    ).astype(int).tolist()

    return [grid], 1, rows


def main():
    pygame.init()

    frames, fps, rows = load_frames(PHOTO)

    font = pygame.font.SysFont(
        "consolas",
        FONT_SIZE
    )

    cw, ch = font.size("M")[0], font.get_linesize()

    screen = pygame.display.set_mode(
        (COLS * cw, rows * ch)
    )

    pygame.display.set_caption("Photo to ASCII Art")

    glyphs = [
        font.render(char, True, INK)
        for char in RAMP
    ]

    # Random reveal timing
    rng = np.random.default_rng(7)

    appear = rng.random(
        (rows, COLS)
    ).tolist()

    clock = pygame.time.Clock()

    start = pygame.time.get_ticks()

    running = True

    while running:

        for event in pygame.event.get():

            if event.type == pygame.QUIT:
                running = False

            if event.type == pygame.KEYDOWN:
                if event.key == pygame.K_ESCAPE:
                    running = False

        t = (pygame.time.get_ticks() - start) / 1000

        reveal = min(1.0, t / INTRO)

        grid = frames[0]

        screen.fill(BG)

        for r in range(rows):

            for c in range(COLS):

                k = grid[r][c]

                if appear[r][c] <= reveal:

                    screen.blit(
                        glyphs[k],
                        (c * cw, r * ch)
                    )

        pygame.display.flip()

        clock.tick(60)

    pygame.quit()


if __name__ == "__main__":
    main()
