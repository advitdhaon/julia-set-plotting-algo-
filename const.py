import pygame
import sys
import math
import numpy as np

# --- Setup ---
pygame.init()
PANEL_W = 220
WIDTH, HEIGHT = 800, 600
screen = pygame.display.set_mode((PANEL_W + WIDTH, HEIGHT))
pygame.display.set_caption("Julia Set Plotter")

# --- Colors ---
BLACK      = (0, 0, 0)
WHITE      = (255, 255, 255)
DARK       = (20, 20, 30)
ACCENT     = (100, 180, 255)
TRACK_COL  = (60, 60, 80)
HANDLE_COL = (100, 180, 255)
TEXT_COL   = (200, 200, 220)

# --- Julia parameters ---
c_real = -0.7
c_imag = 0.27
max_iter = 100

# --- Numpy rendering ---
def render_julia(c_real, c_imag):
    x = np.linspace(-2, 2, WIDTH)
    y = np.linspace(-1.5, 1.5, HEIGHT)
    Z = x[np.newaxis, :] + 1j * y[:, np.newaxis]
    C = complex(c_real, c_imag)

    iteration_map = np.zeros(Z.shape, dtype=float)
    mask = np.ones(Z.shape, dtype=bool)

    for i in range(max_iter):
        Z[mask] = Z[mask] ** 2 + C
        escaped = mask & (np.abs(Z) > 2)
        # smooth coloring
        abz = np.abs(Z[escaped])
        abz = np.maximum(abz, 1.0001)
        smooth = i - np.log2(np.log2(abz))
        iteration_map[escaped] = smooth
        mask[escaped] = False

    return iteration_map

def iter_to_surface(iteration_map):
    norm = iteration_map / max_iter
    r = (norm * 255).astype(np.uint8)
    g = (norm * 150).astype(np.uint8)
    b = ((1 - norm) * 255).astype(np.uint8)
    # inside set = black
    inside = (iteration_map == 0)
    r[inside] = 0
    g[inside] = 0
    b[inside] = 0
    rgb = np.stack([r, g, b], axis=2)
    return pygame.surfarray.make_surface(rgb.transpose(1, 0, 2))

# --- Slider class ---
class Slider:
    def __init__(self, x, y, w, label, min_val, max_val, initial):
        self.x = x
        self.y = y
        self.w = w
        self.label = label
        self.min_val = min_val
        self.max_val = max_val
        self.val = initial
        self.dragging = False

    def handle_x(self):
        frac = (self.val - self.min_val) / (self.max_val - self.min_val)
        return int(self.x + frac * self.w)

    def draw(self, surface, font):
        # Track
        pygame.draw.line(surface, TRACK_COL,
                         (self.x, self.y), (self.x + self.w, self.y), 3)
        # Handle
        hx = self.handle_x()
        pygame.draw.circle(surface, HANDLE_COL, (hx, self.y), 8)
        pygame.draw.circle(surface, WHITE, (hx, self.y), 4)
        # Label + value
        label_surf = font.render(self.label, True, TEXT_COL)
        val_surf   = font.render(f"{self.val:.3f}", True, ACCENT)
        surface.blit(label_surf, (self.x, self.y - 22))
        surface.blit(val_surf,   (self.x + self.w - val_surf.get_width(), self.y - 22))

    def handle_event(self, event):
        if event.type == pygame.MOUSEBUTTONDOWN:
            hx = self.handle_x()
            dist = math.hypot(event.pos[0] - hx, event.pos[1] - self.y)
            if dist < 12:
                self.dragging = True
        elif event.type == pygame.MOUSEBUTTONUP:
            self.dragging = False
        elif event.type == pygame.MOUSEMOTION and self.dragging:
            frac = (event.pos[0] - self.x) / self.w
            frac = max(0, min(1, frac))
            self.val = self.min_val + frac * (self.max_val - self.min_val)
            return True  # value changed
        return False

# --- Sliders ---
font = pygame.font.SysFont("consolas", 13)
slider_real = Slider(20, 160, 180, "Real (a)", -2.0, 2.0, c_real)
slider_imag = Slider(20, 260, 180, "Imag (b)", -2.0, 2.0, c_imag)

# --- Initial render ---
fractal_surface = iter_to_surface(render_julia(c_real, c_imag))
needs_update = False
update_timer = 0

clock = pygame.time.Clock()

# --- Main loop ---
while True:
    dt = clock.tick(60)

    for event in pygame.event.get():
        if event.type == pygame.QUIT:
            pygame.quit()
            sys.exit()

        changed_r = slider_real.handle_event(event)
        changed_i = slider_imag.handle_event(event)

        if changed_r or changed_i:
            needs_update = True
            update_timer = 0

    # Re-render only after slider stops moving for 100ms
    if needs_update:
        update_timer += dt
        if update_timer >= 100:
            fractal_surface = iter_to_surface(
                render_julia(slider_real.val, slider_imag.val)
            )
            needs_update = False

    # --- Draw ---
    screen.fill(DARK)

    # Left panel
    pygame.draw.rect(screen, (30, 30, 45), (0, 0, PANEL_W, HEIGHT))
    pygame.draw.line(screen, TRACK_COL, (PANEL_W, 0), (PANEL_W, HEIGHT), 1)

    # Title
    title = font.render("JULIA SET", True, ACCENT)
    screen.blit(title, (20, 30))

    # C value display
    c_text = font.render(f"c = {slider_real.val:.3f} + {slider_imag.val:.3f}i", True, TEXT_COL)
    screen.blit(c_text, (20, 60))

    # Sliders
    slider_real.draw(screen, font)
    slider_imag.draw(screen, font)

    # Hint
    hint = font.render("drag sliders to explore", True, (80, 80, 100))
    screen.blit(hint, (20, HEIGHT - 40))

    # Fractal
    screen.blit(fractal_surface, (PANEL_W, 0))

    pygame.display.update()