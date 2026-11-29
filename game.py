import random
import pygame


def get_game_presets():
    # Nested data: difficulty presets with 2D castle room grid and [row, col] positions
    return {
        "easy": {
            "rows": 4,
            "cols": 5,
            "start": [0, 0],
            "crown": [1, 4],
            "exit": [3, 4],
            "hearts": 4,
            "barrels": [[0, 2], [2, 1], [2, 3]],
            "gadgets": {"pebbles": 3, "smoke_bombs": 2},
            "guards": [
                {"name": "Guard Kael", "pos": [1, 2], "dir": [0, -1], "reach": 1, "distracted": False},
                {"name": "Guard Mira", "pos": [2, 4], "dir": [-1, 0], "reach": 1, "distracted": False},
            ],
        },
        "normal": {
            "rows": 5,
            "cols": 6,
            "start": [0, 0],
            "crown": [2, 5],
            "exit": [4, 5],
            "hearts": 3,
            "barrels": [[0, 2], [1, 4], [3, 1], [3, 4]],
            "gadgets": {"pebbles": 2, "smoke_bombs": 1},
            "guards": [
                {"name": "Guard Kael", "pos": [1, 2], "dir": [0, -1], "reach": 2, "distracted": False},
                {"name": "Guard Bram", "pos": [2, 3], "dir": [1, 0], "reach": 2, "distracted": False},
                {"name": "Guard Mira", "pos": [3, 5], "dir": [0, -1], "reach": 2, "distracted": False},
            ],
        },
    }


def create_state(mode):
    presets = get_game_presets()
    p = presets[mode]

    guards_copy = []
    for g in p["guards"]:
        guards_copy.append({
            "name": g["name"],
            "pos": list(g["pos"]),
            "dir": list(g["dir"]),
            "reach": g["reach"],
            "distracted": g["distracted"],
        })

    barrels_copy = []
    for b in p["barrels"]:
        barrels_copy.append(list(b))

    return {
        "mode": mode,
        "rows": p["rows"],
        "cols": p["cols"],
        "ninja": list(p["start"]),
        "crown": list(p["crown"]),
        "exit": list(p["exit"]),
        "hearts": p["hearts"],
        "barrels": barrels_copy,
        "gadgets": dict(p["gadgets"]),
        "guards": guards_copy,
        "has_crown": False,
        "is_hidden": False,
        "smoke_active": False,
        "distraction": None,
        "turn": 1,
        "status": "Grab 👑 first, then sneak to 🚪 without getting caught in 💡!",
        "game_over": False,
        "won": False,
        "scout_text": "Tip: Click Peek Slice to preview a slice of rows ahead.",
    }


def in_bounds(r, c, rows, cols):
    return 0 <= r < rows and 0 <= c < cols


def get_guard_lit_cells(guard, rows, cols):
    lit = []
    dr, dc = guard["dir"]
    step = 1
    while step <= guard["reach"]:
        nr = guard["pos"][0] + dr * step
        nc = guard["pos"][1] + dc * step
        if in_bounds(nr, nc, rows, cols):
            lit.append([nr, nc])
        step += 1
    return lit


def get_scout_slice(state):
    row_labels = []
    for r in range(state["rows"]):
        row_items = []
        for c in range(state["cols"]):
            pos = [r, c]
            if pos == state["exit"]:
                row_items.append("🚪")
            elif pos == state["crown"] and not state["has_crown"]:
                row_items.append("👑")
            elif pos in state["barrels"]:
                row_items.append("🛢️")
            else:
                row_items.append("·")
        row_labels.append(f"R{r}:[{' '.join(row_items)}]")

    start_r = max(0, state["ninja"][0])
    sliced_rows = row_labels[start_r : start_r + 2]
    return "   |   ".join(sliced_rows)


def pick_guard_direction(guard, distraction):
    if distraction is not None and not guard["distracted"]:
        gr, gc = guard["pos"]
        dr_target, dc_target = distraction
        if abs(dr_target - gr) >= abs(dc_target - gc):
            if dr_target < gr:
                return [-1, 0]
            elif dr_target > gr:
                return [1, 0]
        if dc_target < gc:
            return [0, -1]
        elif dc_target > gc:
            return [0, 1]
        return list(guard["dir"])

    if random.choice(["step", "turn", "step"]) == "turn":
        return random.choice([[-1, 0], [1, 0], [0, -1], [0, 1]])
    return list(guard["dir"])


def advance_guards_and_check(state):
    if state["ninja"] == state["crown"] and not state["has_crown"]:
        state["has_crown"] = True
        state["status"] = "👑 Crown claimed! Now sneak to the Exit 🚪!"

    if state["ninja"] == state["exit"] and state["has_crown"]:
        state["won"] = True
        state["game_over"] = True
        state["status"] = "🎉 VICTORY! You escaped the castle with the Crown!"
        return
    elif state["ninja"] == state["exit"] and not state["has_crown"]:
        state["status"] = "At the Exit 🚪, but grab the Crown 👑 first!"

    for guard in state["guards"]:
        guard["dir"] = pick_guard_direction(guard, state["distraction"])
        if state["distraction"] is not None and not guard["distracted"]:
            guard["distracted"] = True

        nr = guard["pos"][0] + guard["dir"][0]
        nc = guard["pos"][1] + guard["dir"][1]
        if not in_bounds(nr, nc, state["rows"], state["cols"]):
            guard["dir"] = [-guard["dir"][0], -guard["dir"][1]]
            nr = guard["pos"][0] + guard["dir"][0]
            nc = guard["pos"][1] + guard["dir"][1]
        if in_bounds(nr, nc, state["rows"], state["cols"]):
            guard["pos"] = [nr, nc]

    caught = False
    if not state["is_hidden"] and not state["smoke_active"]:
        for guard in state["guards"]:
            lit = get_guard_lit_cells(guard, state["rows"], state["cols"])
            if state["ninja"] in lit or state["ninja"] == guard["pos"]:
                caught = True
                break

    if caught and not state["smoke_active"]:
        state["hearts"] -= 1
        if state["hearts"] <= 0:
            state["hearts"] = 0
            state["game_over"] = True
            state["status"] = "🚨 CAUGHT! Out of hearts. Click Restart to play again."
        else:
            state["ninja"] = [0, 0]
            state["status"] = f"💡 Spotted! Back to start. Hearts left: {state['hearts']}"
    else:
        if not state["game_over"]:
            state["status"] = f"Turn {state['turn']} complete — stayed in the shadows!"

    state["turn"] += 1


def apply_move(state, dr, dc):
    if state["game_over"]:
        return
    state["is_hidden"] = False
    state["smoke_active"] = False
    state["distraction"] = None
    for g in state["guards"]:
        g["distracted"] = False

    nr = state["ninja"][0] + dr
    nc = state["ninja"][1] + dc
    if in_bounds(nr, nc, state["rows"], state["cols"]):
        state["ninja"] = [nr, nc]
        advance_guards_and_check(state)
    else:
        state["status"] = "🧱 Castle wall! Choose another direction."


def apply_gadget_or_peek(state, action):
    if state["game_over"]:
        return

    if action == "hide":
        state["smoke_active"] = False
        state["distraction"] = None
        if state["ninja"] in state["barrels"]:
            state["is_hidden"] = True
            state["status"] = "🛢️ Hidden inside a barrel! Safe from flashlights this turn."
        else:
            state["is_hidden"] = False
            state["status"] = "No barrel 🛢️ on this tile! Move onto a barrel first."
        advance_guards_and_check(state)

    elif action == "pebble":
        state["is_hidden"] = False
        state["smoke_active"] = False
        if state["gadgets"]["pebbles"] > 0:
            state["gadgets"]["pebbles"] -= 1
            target_r = min(state["rows"] - 1, state["ninja"][0] + 1)
            target_c = min(state["cols"] - 1, state["ninja"][1] + 2)
            state["distraction"] = [target_r, target_c]
            state["status"] = f"🔊 Tossed pebble to ({target_r}, {target_c}) to lure guards!"
        else:
            state["status"] = "No pebbles left!"
        advance_guards_and_check(state)

    elif action == "smoke":
        state["is_hidden"] = False
        state["distraction"] = None
        if state["gadgets"]["smoke_bombs"] > 0 and not state["smoke_active"]:
            state["gadgets"]["smoke_bombs"] -= 1
            state["smoke_active"] = True
            state["status"] = "💨 Smoke bomb active! Unseen in guard light this turn."
        else:
            state["status"] = "No smoke bombs left!"
        advance_guards_and_check(state)

    elif action == "peek":
        state["scout_text"] = "Peek Slice: " + get_scout_slice(state)
        state["status"] = "👀 Scouted room slice without ending your turn."


def get_emoji_font(size):
    for font_name in ["Segoe UI Emoji", "Apple Color Emoji", "Noto Color Emoji", "Arial"]:
        f = pygame.font.SysFont(font_name, size)
        if f is not None:
            return f
    return pygame.font.Font(None, size)


def draw_button(screen, ui_font, emoji_font, rect, label, bg_color, hover=False):
    color = tuple(min(255, c + 24) for c in bg_color) if hover else bg_color
    pygame.draw.rect(screen, color, rect, border_radius=8)
    pygame.draw.rect(screen, (215, 225, 248), rect, width=2, border_radius=8)
    font_to_use = emoji_font if any(ord(ch) > 127 for ch in label) else ui_font
    surf = font_to_use.render(label, True, (255, 255, 255))
    screen.blit(surf, surf.get_rect(center=rect.center))


def run_gui():
    pygame.init()
    width, height = 1140, 650
    screen = pygame.display.set_mode((width, height))
    pygame.display.set_caption("Shadow Ninja: Escape the Castle")
    clock = pygame.time.Clock()

    title_font = pygame.font.SysFont("Arial", 25, bold=True)
    hud_font = get_emoji_font(17)
    ui_font = pygame.font.SysFont("Arial", 14, bold=True)
    small_font = pygame.font.SysFont("Arial", 13)
    cell_emoji_font = get_emoji_font(28)
    badge_emoji_font = get_emoji_font(16)

    state = create_state("easy")

    easy_rect = pygame.Rect(830, 18, 135, 36)
    norm_rect = pygame.Rect(975, 18, 145, 36)

    # Movement buttons (left)
    up_rect = pygame.Rect(105, 485, 85, 38)
    left_rect = pygame.Rect(15, 529, 85, 38)
    down_rect = pygame.Rect(105, 529, 85, 38)
    right_rect = pygame.Rect(195, 529, 85, 38)

    # Gadget & utility buttons (right)
    hide_rect = pygame.Rect(310, 505, 145, 44)
    pebble_rect = pygame.Rect(465, 505, 155, 44)
    smoke_rect = pygame.Rect(630, 505, 155, 44)
    peek_rect = pygame.Rect(795, 505, 145, 44)
    restart_rect = pygame.Rect(955, 505, 165, 44)

    running = True
    while running:
        mouse_pos = pygame.mouse.get_pos()

        for event in pygame.event.get():
            if event.type == pygame.QUIT:
                running = False
            elif event.type == pygame.MOUSEBUTTONDOWN and event.button == 1:
                if easy_rect.collidepoint(mouse_pos):
                    state = create_state("easy")
                elif norm_rect.collidepoint(mouse_pos):
                    state = create_state("normal")
                elif up_rect.collidepoint(mouse_pos):
                    apply_move(state, -1, 0)
                elif down_rect.collidepoint(mouse_pos):
                    apply_move(state, 1, 0)
                elif left_rect.collidepoint(mouse_pos):
                    apply_move(state, 0, -1)
                elif right_rect.collidepoint(mouse_pos):
                    apply_move(state, 0, 1)
                elif hide_rect.collidepoint(mouse_pos):
                    apply_gadget_or_peek(state, "hide")
                elif pebble_rect.collidepoint(mouse_pos):
                    apply_gadget_or_peek(state, "pebble")
                elif smoke_rect.collidepoint(mouse_pos):
                    apply_gadget_or_peek(state, "smoke")
                elif peek_rect.collidepoint(mouse_pos):
                    apply_gadget_or_peek(state, "peek")
                elif restart_rect.collidepoint(mouse_pos):
                    state = create_state(state["mode"])

        screen.fill((16, 19, 31))

        # Title & Difficulty Buttons
        screen.blit(title_font.render("SHADOW NINJA: ESCAPE THE CASTLE", True, (124, 245, 186)), (24, 20))
        draw_button(
            screen, ui_font, badge_emoji_font, easy_rect,
            "Easy" + (" ✓" if state["mode"] == "easy" else ""),
            (42, 138, 92) if state["mode"] == "easy" else (55, 63, 88),
            easy_rect.collidepoint(mouse_pos),
        )
        draw_button(
            screen, ui_font, badge_emoji_font, norm_rect,
            "Normal" + (" ✓" if state["mode"] == "normal" else ""),
            (168, 62, 62) if state["mode"] == "normal" else (55, 63, 88),
            norm_rect.collidepoint(mouse_pos),
        )

        # HUD Stats
        hearts_str = "❤️ " * state["hearts"] if state["hearts"] > 0 else "💔"
        crown_str = "👑 YES" if state["has_crown"] else "👑 NO"
        hud_line = (
            f"Mode: {state['mode'].upper()}   |   Turn: {state['turn']}   |   "
            f"{hearts_str}   |   {crown_str}   |   "
            f"🪨 Pebbles: {state['gadgets']['pebbles']}   |   "
            f"💨 Smoke: {state['gadgets']['smoke_bombs']}"
        )
        screen.blit(hud_font.render(hud_line, True, (242, 245, 255)), (24, 66))

        # Instructions Banner
        guide_rect = pygame.Rect(24, 96, 1092, 34)
        pygame.draw.rect(screen, (24, 29, 46), guide_rect, border_radius=6)
        screen.blit(
            small_font.render(
                "How to Play: Grab 👑 first, then reach 🚪. Avoid 💡 flashlight tiles unless on 🛢️ (Hide Barrel) or using 💨 (Smoke Bomb). Use 🪨 to lure guards!",
                True, (186, 198, 232),
            ),
            (36, 106),
        )

        # 2D Room Grid (left)
        grid_box = pygame.Rect(24, 140, 675, 285)
        pygame.draw.rect(screen, (22, 26, 42), grid_box, border_radius=8)
        pygame.draw.rect(screen, (58, 69, 104), grid_box, width=2, border_radius=8)

        lit_cells = []
        for g in state["guards"]:
            for cell in get_guard_lit_cells(g, state["rows"], state["cols"]):
                if cell not in lit_cells:
                    lit_cells.append(cell)

        rows, cols = state["rows"], state["cols"]
        pad_x, pad_y = 36, 152
        gap = 8
        cell_w = (651 - gap * (cols - 1)) // cols
        cell_h = (261 - gap * (rows - 1)) // rows

        for r in range(rows):
            for c in range(cols):
                pos = [r, c]
                x1 = pad_x + c * (cell_w + gap)
                y1 = pad_y + r * (cell_h + gap)
                rect = pygame.Rect(x1, y1, cell_w, cell_h)

                fill = (35, 41, 62)
                if pos in lit_cells:
                    fill = (118, 94, 28)
                if pos == state["exit"]:
                    fill = (33, 105, 70)

                pygame.draw.rect(screen, fill, rect, border_radius=7)
                pygame.draw.rect(screen, (96, 110, 150), rect, width=2, border_radius=7)

                # Corner/bottom props
                if pos in state["barrels"]:
                    barrel_surf = badge_emoji_font.render("🛢️", True, (255, 255, 255))
                    screen.blit(barrel_surf, (x1 + 6, y1 + cell_h - 24))

                if pos == state["crown"] and not state["has_crown"]:
                    crown_surf = cell_emoji_font.render("👑", True, (255, 255, 255))
                    screen.blit(crown_surf, crown_surf.get_rect(center=(x1 + cell_w // 2, y1 + cell_h // 2)))

                if pos == state["exit"]:
                    exit_surf = cell_emoji_font.render("🚪", True, (255, 255, 255))
                    screen.blit(exit_surf, exit_surf.get_rect(center=(x1 + cell_w // 2, y1 + cell_h // 2)))

                if state["distraction"] == pos:
                    noise_surf = badge_emoji_font.render("🔊", True, (255, 255, 255))
                    screen.blit(noise_surf, (x1 + cell_w - 26, y1 + 4))

                guard_here = None
                for g in state["guards"]:
                    if g["pos"] == pos:
                        guard_here = g
                        break

                if guard_here is not None:
                    dr, dc = guard_here["dir"]
                    arrow = "↑" if dr == -1 else ("↓" if dr == 1 else ("←" if dc == -1 else "→"))
                    gx = x1 + cell_w // 2 + (14 if state["ninja"] == pos else 0)
                    gy = y1 + cell_h // 2
                    grd_surf = cell_emoji_font.render("💂", True, (255, 255, 255))
                    screen.blit(grd_surf, grd_surf.get_rect(center=(gx, gy)))
                    arr_surf = ui_font.render(arrow, True, (255, 135, 135))
                    screen.blit(arr_surf, (x1 + cell_w - 18, y1 + cell_h - 22))

                if state["ninja"] == pos:
                    nx = x1 + cell_w // 2 + (-14 if guard_here is not None else 0)
                    ny = y1 + cell_h // 2
                    ninja_icon = "💨" if state["smoke_active"] else "🥷"
                    nin_surf = cell_emoji_font.render(ninja_icon, True, (255, 255, 255))
                    screen.blit(nin_surf, nin_surf.get_rect(center=(nx, ny)))
                    if state["is_hidden"]:
                        hid_surf = small_font.render("HID", True, (125, 245, 186))
                        screen.blit(hid_surf, (x1 + 6, y1 + 4))

        # Legend Panel (right)
        legend_box = pygame.Rect(715, 140, 401, 285)
        pygame.draw.rect(screen, (22, 26, 42), legend_box, border_radius=8)
        pygame.draw.rect(screen, (58, 69, 104), legend_box, width=2, border_radius=8)
        screen.blit(ui_font.render("ROOM LEGEND", True, (124, 245, 186)), (733, 154))

        legend_rows = [
            ("🥷", "You (Ninja) — 💨 when Smoke Bomb is active"),
            ("💂 →←↑↓", "Patrolling Guard & facing direction"),
            ("💡 (Gold)", "Guard Flashlight Beam (Danger unless hidden/smoke)"),
            ("🛢️", "Hiding Barrel (click Hide Barrel on this tile)"),
            ("👑", "Golden Crown (grab before leaving)"),
            ("🚪", "Castle Exit (escape once you have 👑)"),
            ("🔊", "Pebble noise luring guards"),
        ]
        ly = 184
        for icon, desc in legend_rows:
            screen.blit(badge_emoji_font.render(icon, True, (255, 255, 255)), (733, ly))
            screen.blit(small_font.render(desc, True, (222, 230, 250)), (815, ly + 2))
            ly += 32

        # Status & Scout Slice Output
        status_col = (120, 250, 160) if state["won"] else ((255, 112, 112) if state["game_over"] else (255, 232, 132))
        screen.blit(hud_font.render(state["status"], True, status_col), (24, 436))
        screen.blit(hud_font.render(state["scout_text"], True, (140, 235, 255)), (24, 460))

        # Movement & Action Buttons
        draw_button(screen, ui_font, badge_emoji_font, up_rect, "↑ Up", (44, 96, 168), up_rect.collidepoint(mouse_pos))
        draw_button(screen, ui_font, badge_emoji_font, left_rect, "← Left", (44, 96, 168), left_rect.collidepoint(mouse_pos))
        draw_button(screen, ui_font, badge_emoji_font, down_rect, "↓ Down", (44, 96, 168), down_rect.collidepoint(mouse_pos))
        draw_button(screen, ui_font, badge_emoji_font, right_rect, "→ Right", (44, 96, 168), right_rect.collidepoint(mouse_pos))

        draw_button(screen, ui_font, badge_emoji_font, hide_rect, "🛢️ Hide Barrel", (140, 88, 35), hide_rect.collidepoint(mouse_pos))
        draw_button(screen, ui_font, badge_emoji_font, pebble_rect, "🪨 Throw Pebble", (110, 70, 164), pebble_rect.collidepoint(mouse_pos))
        draw_button(screen, ui_font, badge_emoji_font, smoke_rect, "💨 Smoke Bomb", (58, 122, 88), smoke_rect.collidepoint(mouse_pos))
        draw_button(screen, ui_font, badge_emoji_font, peek_rect, "👀 Peek Slice", (45, 124, 136), peek_rect.collidepoint(mouse_pos))
        draw_button(screen, ui_font, badge_emoji_font, restart_rect, "🔄 Restart", (74, 84, 115), restart_rect.collidepoint(mouse_pos))

        pygame.display.flip()
        clock.tick(60)

    pygame.quit()


if __name__ == "__main__":
    run_gui()