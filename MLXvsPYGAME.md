# usedlib.md: pygame functions vs MLX42 equivalents

Subject rule:

> A graphical library is considered similar to MLX if each function you use has an equivalent in the MLX library. If a function you rely on has no MLX equivalent, it is not allowed.

**Important:** this table is my interpretation of that rule. The subject does not name pygame. Confirm with staff (and the evaluation sheet) that pygame is accepted at all, and keep the list of pygame calls you use short so you can defend each one.

Legend:

- ✅ **Allowed**: a direct MLX42 equivalent exists.
- ⚠️ **Arguable**: a loose or partial equivalent. Be ready to justify it, or avoid it.
- ❌ **Not allowed**: no MLX42 equivalent. Implement it yourself in plain Python.

MLX42 names below are the C API names. Check `include/MLX42/MLX42.h` in your clone for exact signatures.

**Binding status in `libmlx.py`** (the Python FFI file):

- Already bound: `mlx_init`, `mlx_terminate`, `mlx_loop`, `mlx_close_window`, `mlx_set_setting`, `mlx_get_time`, `mlx_new_image`, `mlx_image_to_window`, `mlx_delete_image`, `mlx_put_pixel`, `mlx_is_key_down`, `mlx_loop_hook`, `mlx_strerror`, `mlx_get_errno`.
- Everything else must be declared by you with `ctypes` (`argtypes` / `restype`) in your own wrapper. Do not edit `libmlx.py`. Check export with `nm -D libmlx42.so | grep mlx_`.

---

## 1. Initialization, window and main loop

| pygame | MLX42 equivalent | Status | Notes |
|---|---|---|---|
| `pygame.init()` | `mlx_init(w, h, title, resize)` | ✅ | One call creates the window and the context. |
| `pygame.display.set_mode((w, h))` | `mlx_init(w, h, title, resize)` | ✅ | Same call as above. |
| `pygame.display.set_caption(t)` | `mlx_set_window_title(mlx, t)` | ✅ | Needs your own ctypes declaration. |
| `pygame.display.set_icon(surf)` | `mlx_set_icon(mlx, texture)` | ✅ | Needs your own ctypes declaration. |
| `pygame.display.get_surface().get_size()` | `mlx->width`, `mlx->height` | ✅ | Fields of `mlx_t`. |
| `pygame.display.toggle_fullscreen()` | `mlx_set_setting(MLX_FULLSCREEN, 1)` | ⚠️ | Set before `mlx_init`. Not a runtime toggle. |
| `pygame.display.flip()` / `update()` | automatic inside `mlx_loop` | ✅ | No call needed. MLX draws after each loop hook. |
| `pygame.quit()` | `mlx_terminate(mlx)` | ✅ | Call it once, also on Ctrl+C. |
| `while running:` main loop | `mlx_loop(mlx)` + `mlx_loop_hook(...)` | ✅ | Your frame code goes in the hook. |
| `running = False` / `sys.exit()` | `mlx_close_window(mlx)` | ✅ | Stops `mlx_loop`. |
| `pygame.display.set_mode(..., RESIZABLE)` | `mlx_init(..., resize=True)` | ✅ | Last argument of `mlx_init`. |
| `pygame.display.set_mode(..., NOFRAME)` | `mlx_set_setting(MLX_DECORATED, 0)` | ✅ | Before `mlx_init`. |
| `pygame.display.get_window_position` | `mlx_get_window_pos(mlx, &x, &y)` | ✅ | Own declaration. |
| `pygame.display.set_window_position` | `mlx_set_window_pos(mlx, x, y)` | ✅ | Own declaration. |
| `pygame.display.set_mode` size change | `mlx_set_window_size(mlx, w, h)` | ✅ | Own declaration. |
| `pygame.display.get_desktop_sizes()` | `mlx_get_monitor_size(index, &w, &h)` | ✅ | Own declaration. |

---

## 2. Surfaces and images

| pygame | MLX42 equivalent | Status | Notes |
|---|---|---|---|
| `pygame.Surface((w, h))` | `mlx_new_image(mlx, w, h)` | ✅ | Returns an `mlx_image_t`. |
| `Surface.blit(img, (x, y))` on screen | `mlx_image_to_window(mlx, img, x, y)` | ✅ | Creates an *instance* shown in the window. |
| Move a sprite each frame | `img->instances[i].x / .y` | ✅ | Change the instance position, no redraw. |
| Show or hide a sprite | `img->instances[i].enabled` / `img->enabled` | ✅ | Boolean field. |
| Layer order (draw order) | `mlx_set_instance_depth(inst, z)` | ✅ | Own declaration. Or create images in draw order. |
| Delete a surface | `mlx_delete_image(mlx, img)` | ✅ | |
| `Surface.set_at((x, y), color)` | `mlx_put_pixel(img, x, y, color)` | ✅ | Color is `0xRRGGBBAA`. |
| `Surface.fill(color)` (whole surface) | loop of `mlx_put_pixel`, or write `img->pixels` | ⚠️ | No `fill` in MLX. Allowed if you write pixels yourself. |
| `Surface.fill(color, rect)` | loop of `mlx_put_pixel`, or write `img->pixels` | ⚠️ | Same. Write your own `fill_rect`. |
| `Surface.get_at((x, y))` | read `img->pixels` directly | ⚠️ | No function. Read the RGBA bytes yourself. |
| `Surface.get_width()` / `get_height()` | `img->width`, `img->height` | ✅ | Struct fields. |
| `Surface.blit(img, pos)` onto another surface | `mlx_draw_texture(img, texture, x, y)` | ⚠️ | Textures only. Available in recent MLX42 versions. Check the header. |
| `pygame.transform.scale(surf, size)` | `mlx_resize_image(img, w, h)` | ✅ | Own declaration. |
| `pygame.Surface.copy()` | `mlx_texture_to_image` / manual copy of `pixels` | ⚠️ | No direct function. |
| `pygame.Surface.subsurface` / `Surface.blit(area=...)` | `mlx_texture_area_to_image(mlx, tex, xy, wh)` | ⚠️ | Used for spritesheets. Check the header. |
| `pygame.Surface.convert()` / `convert_alpha()` | none | ❌ | Not needed. MLX images are RGBA already. |
| `Surface.set_alpha()` / `set_colorkey()` | write the alpha byte yourself in `pixels` | ❌ | No function. Do it manually in pixels. |
| `pygame.transform.rotate` / `flip` / `smoothscale` | none | ❌ | Prepare rotated sprites yourself (swap pixels). |
| `pygame.mask.*` (collision masks) | none | ❌ | |

---

## 3. Loading images (textures)

| pygame | MLX42 equivalent | Status | Notes |
|---|---|---|---|
| `pygame.image.load("x.png")` | `mlx_load_png(path)` → `mlx_texture_t*` | ✅ | Then `mlx_texture_to_image(mlx, tex)`. |
| `pygame.image.load("x.xpm")` | `mlx_load_xpm42(path)` | ✅ | |
| Texture to a drawable surface | `mlx_texture_to_image(mlx, tex)` | ✅ | |
| Free a loaded image | `mlx_delete_texture(tex)` | ✅ | |
| `pygame.image.save` | none | ❌ | |
| `pygame.image.fromstring` / `tostring` | none | ❌ | Handle bytes yourself through `img->pixels`. |

None of these loading functions are bound in `libmlx.py`: declare them yourself.

---

## 4. Text

| pygame | MLX42 equivalent | Status | Notes |
|---|---|---|---|
| `pygame.font.init()` | not needed | ✅ | |
| `font.render(text, ...)` + `blit` | `mlx_put_string(mlx, text, x, y)` | ⚠️ | Closest match. It returns an image. Fixed built-in font only. |
| `pygame.font.Font(file, size)` custom font | none | ❌ | MLX42 has only its own font. Draw a bitmap font yourself if you need more. |
| `pygame.font.SysFont(...)` | none | ❌ | |
| `font.size(text)` | none | ❌ | Compute from the fixed character size. |
| Re-render changing text | `mlx_delete_image` then `mlx_put_string` again | ✅ | Do it only when the value changes. |

---

## 5. Keyboard input

| pygame | MLX42 equivalent | Status | Notes |
|---|---|---|---|
| `pygame.key.get_pressed()[K_x]` | `mlx_is_key_down(mlx, MLX_KEY_X)` | ✅ | Held-key polling. Bound in `libmlx.py`. |
| `event.type == KEYDOWN` | `mlx_key_hook(mlx, func, param)` with `MLX_PRESS` | ✅ | Own declaration. Or detect "just pressed" yourself by comparing frames. |
| `event.type == KEYUP` | `mlx_key_hook(...)` with `MLX_RELEASE` | ✅ | |
| Key repeat | `MLX_REPEAT` in `mlx_key_hook` | ✅ | |
| `K_UP/DOWN/LEFT/RIGHT` | `MLX_KEY_UP/DOWN/LEFT/RIGHT` | ✅ | |
| `K_w, K_a, K_s, K_d` | `MLX_KEY_W/A/S/D` | ✅ | |
| `K_ESCAPE`, `K_RETURN`, `K_SPACE`, `K_BACKSPACE` | `MLX_KEY_ESCAPE/ENTER/SPACE/BACKSPACE` | ✅ | |
| `K_0`..`K_9`, `K_a`..`K_z` | `MLX_KEY_0`..`9`, `MLX_KEY_A`..`Z` | ✅ | Use for name entry. |
| Modifier keys (`KMOD_SHIFT`) | `MLX_KEY_LEFT_SHIFT` etc. | ✅ | |
| `pygame.key.set_repeat()` | none | ❌ | Handle repeat yourself with timers. |
| `event.unicode` (typed character) | none | ❌ | Map key codes to characters yourself. |

---

## 6. Events and window hooks

| pygame | MLX42 equivalent | Status | Notes |
|---|---|---|---|
| `pygame.event.get()` loop | hooks (`mlx_loop_hook`, `mlx_key_hook`, ...) | ✅ | MLX is callback-based, not queue-based. |
| `event.type == QUIT` | `mlx_close_hook(mlx, func, param)` | ✅ | Own declaration. |
| `event.type == VIDEORESIZE` | `mlx_resize_hook(mlx, func, param)` | ✅ | Own declaration. |
| `event.type == MOUSEBUTTONDOWN/UP` | `mlx_mouse_hook(mlx, func, param)` | ✅ | |
| `event.type == MOUSEMOTION` | `mlx_cursor_hook(mlx, func, param)` | ✅ | |
| `event.type == MOUSEWHEEL` | `mlx_scroll_hook(mlx, func, param)` | ✅ | |
| `pygame.event.post()` / custom events | none | ❌ | Use your own Python event queue. |
| `pygame.event.pump()` / `wait()` | none | ❌ | Not needed with `mlx_loop`. |

---

## 7. Mouse

| pygame | MLX42 equivalent | Status | Notes |
|---|---|---|---|
| `pygame.mouse.get_pos()` | `mlx_get_mouse_pos(mlx, &x, &y)` | ✅ | Own declaration. |
| `pygame.mouse.get_pressed()` | `mlx_is_mouse_down(mlx, MLX_MOUSE_BUTTON_LEFT)` | ✅ | |
| `pygame.mouse.set_pos()` | `mlx_set_mouse_pos(mlx, x, y)` | ✅ | |
| `pygame.mouse.set_visible(False)` | `mlx_set_cursor_mode(mlx, MLX_MOUSE_HIDDEN)` | ✅ | |
| `pygame.mouse.set_cursor()` | `mlx_create_std_cursor` + `mlx_set_cursor` | ✅ | |

Pac-Man does not need the mouse.

---

## 8. Time

| pygame | MLX42 equivalent | Status | Notes |
|---|---|---|---|
| `pygame.time.get_ticks()` | `mlx_get_time()` | ✅ | Seconds as a double. Bound in `libmlx.py`. |
| `clock.get_time()` / delta time | `mlx->delta_time` | ✅ | Seconds of the last frame. Field of `mlx_t`. |
| `pygame.time.Clock().tick(fps)` | none | ❌ | MLX has no FPS cap. Use delta time or `time.monotonic()` accumulators. |
| `pygame.time.wait()` / `delay()` | none | ❌ | Never block in the loop. Use timers. |
| `pygame.time.set_timer()` | none | ❌ | Keep your own countdowns (level timer, ghost respawn, power pellet). |

---

## 9. Drawing primitives

| pygame | MLX42 equivalent | Status | Notes |
|---|---|---|---|
| `pygame.draw.rect` | none | ❌ | Write `fill_rect` with `mlx_put_pixel` or direct pixel writes. |
| `pygame.draw.circle` | none | ❌ | Loop pixels with `dx² + dy² <= r²`. Good for Pac-Man, dots, ghosts. |
| `pygame.draw.line` / `lines` | none | ❌ | Bresenham yourself. |
| `pygame.draw.polygon` / `ellipse` / `arc` | none | ❌ | Compute the pixels yourself. |
| `pygame.gfxdraw.*` | none | ❌ | |

---

## 10. Objects and helpers (all NOT allowed)

| pygame | Status | What to use instead |
|---|---|---|
| `pygame.Rect` (`colliderect`, `collidepoint`, `inflate`...) | ❌ | Integer tile coordinates `(col, row)` and your own comparisons. |
| `pygame.sprite.Sprite`, `Group`, `spritecollide` | ❌ | Your own `Player` / `Ghost` classes. |
| `pygame.math.Vector2` | ❌ | Tuples or a small dataclass. |
| `pygame.mixer` / `pygame.mixer.Sound` / `music` | ❌ | MLX42 has no audio. No sound. |
| `pygame.joystick` | ❌ | Keyboard only. |
| `pygame.time.Clock` | ❌ | See section 8. |
| `pygame.font.Font(file)` | ❌ | See section 4. |
| `pygame.surfarray`, `pygame.pixelarray` | ❌ | |
| `pygame.scrap`, `pygame.cursors` custom | ❌ | |

---

## Summary: what you can actually use from pygame

Only if staff accepts pygame at all. These are the calls with a real MLX42 equivalent:

```
pygame.init()                      -> mlx_init
pygame.display.set_mode()          -> mlx_init
pygame.display.set_caption()       -> mlx_set_window_title
pygame.display.flip()              -> implicit in mlx_loop
pygame.quit()                      -> mlx_terminate
pygame.Surface((w, h))             -> mlx_new_image
Surface.blit() to the screen       -> mlx_image_to_window
Surface.set_at()                   -> mlx_put_pixel
pygame.image.load()                -> mlx_load_png + mlx_texture_to_image
pygame.transform.scale()           -> mlx_resize_image
pygame.key.get_pressed()           -> mlx_is_key_down
KEYDOWN / KEYUP events             -> mlx_key_hook
QUIT event                         -> mlx_close_hook
pygame.time.get_ticks()            -> mlx_get_time
delta time                         -> mlx->delta_time
main while loop                    -> mlx_loop + mlx_loop_hook
```

Everything else (shapes, `Rect`, `Sprite`, `Clock`, sound, custom fonts, rotations) you implement yourself in plain Python.

## Recommended safe approach

1. Write one `Renderer` class that exposes only the calls in the summary above. The rest of the game never touches the graphics library.
2. Implement `fill_rect`, `draw_circle` and your bitmap font on top of pixel writes.
3. Use grid tiles `(col, row)` for all collisions, and `time.monotonic()` / `delta_time` for all timers.
4. Prefer MLX42 itself (via `libmlx.py`) so there is no doubt about the rule. Use pygame only if staff confirms it, and show in the defense that your wrapper uses only the functions in the summary.
5. In your README, list the graphics library, the functions used, and how each maps to MLX42.