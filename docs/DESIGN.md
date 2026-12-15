# LAC Design System

Chosen direction (ui-ux-pro-max: *server administration dashboard · infrastructure security · developer/education*,
density 8/10): **Swiss minimal, data-dense "operations console"** — in the family of Windows Admin Center,
Cockpit and Portainer. Monochrome "ink" surfaces, one emerald accent, an inset content panel, color reserved for
*meaning* (status), crisp 1px borders instead of heavy shadows, monospace for anything a user could type into a shell.

Implementation: `lac/static/css/app.css` — every value below is a CSS custom property on
`:root, [data-theme="light"]` / `[data-theme="dark"]`. Components use tokens; the raw hex values left in the CSS are
mainly in the always-dark login artwork and the toast icons.
JS that draws (charts, xterm) reads the same tokens via `getComputedStyle`.

## 1. Principles
1. **Status is meaning, not decoration.** Green/amber/red/violet appear only for state. Never color alone:
   every status also has an icon or text label.
2. **The command is the hero.** GUI-CLI panels (planned / executed / verification / educational) are the
   most distinctive part of LAC and get the strongest visual treatment: dark code surface, clear prompt
   glyphs (`$` user, `#` root via helper, `API` internal API), dashed border for "not executed".
3. **Dense but breathable.** 4px grid, 14px body, compact 32px controls, generous section spacing.
4. **Two equal themes.** Dark is not an inverted light theme: surfaces step up in lightness with elevation.
5. **Keyboard first.** Every interactive element has a visible focus ring; motion respects
   `prefers-reduced-motion`.

## 2. Color

### Neutrals (surfaces, text, borders)
| Token | Light | Dark | Use |
|---|---|---|---|
| `--canvas` | `#f4f4f5` | `#08080a` | app background behind the sidebar and the content panel |
| `--panel` (`--bg` is an alias) | `#ffffff` | `#0e0e11` | inset content panel, host card |
| `--bg-elev` | `#ffffff` | `#131316` | cards, modals, inputs, table headers |
| `--bg-sunken` | `#f7f7f8` | `#111114` | wells, status bar, CLI panel |
| `--bg-hover` | `#f3f3f5` | `#19191d` | row / item hover |
| `--bg-active` | `#edf8f3` | `#0f231b` | selected row |
| `--border` | `#e6e6ea` | `#222227` | hairlines |
| `--border-strong` | `#d4d4d8` | `#303037` | inputs, outlined buttons |
| `--border-soft` | `#efeff2` | `#1b1b1f` | dividers inside cards and panels |
| `--text` | `#0a0a0b` | `#fafafa` | primary text (19.8:1 / 17.8:1) |
| `--text-2` | `#52525b` | `#a1a1aa` | secondary (7.7:1 / 7.2:1) |
| `--text-3` | `#6b6b74` | `#8a8a94` | tertiary, captions (5.3:1 / 5.4:1 — AA) |

Contrast ratios are measured on `--bg-elev`.

### Ink and accent
Primary actions use the monochrome "ink" fill; emerald marks focus, the active item and live/run states.

| Token | Light | Dark |
|---|---|---|
| `--ink` (primary buttons, toasts, primary chips) | `#18181b` | `#fafafa` |
| `--ink-hover` | `#2f2f35` | `#e4e4e7` |
| `--on-ink` (text on ink) | `#ffffff` | `#09090b` |
| `--accent` (focus, active icons) | `#059669` | `#34d399` |
| `--accent-hover` | `#047857` | `#6ee7b7` |
| `--accent-soft` (tints) | `#e9f8f1` | `#0c271d` |
| `--accent-text` (links) | `#047857` | `#6ee7b7` |
| `--accent-glow` | `rgba(16,185,129,.18)` | `rgba(52,211,153,.16)` |
| `--focus-ring` | `rgba(5,150,105,.32)` | `rgba(52,211,153,.38)` |

### Status (text color / soft background) — each has an icon or a dot with a label
| Meaning | Token | Light | Dark | Icon |
|---|---|---|---|---|
| Success / active / verified | `--ok` / `--ok-soft` | `#15803d` / `#eefbf3` | `#4ade80` / `#0d2417` | check |
| Warning / confirm / pending rollback | `--warn` / `--warn-soft` | `#b45309` / `#fff8eb` | `#fbbf24` / `#2a1f08` | alert |
| Danger / failed / destructive | `--err` / `--err-soft` | `#dc2626` / `#fef1f1` | `#f87171` / `#2c1214` | x |
| Info / no change | `--info` / `--info-soft` | `#2563eb` / `#eff5ff` | `#60a5fa` / `#0f1d33` | info |
| **Permission required** (needs root helper) | `--perm` / `--perm-soft` | `#a21caf` / `#fcf1fd` | `#e879f9` / `#2a0f2d` | lock |

All status colors reach ≥4.5:1 on `--bg-elev` and on their soft background, with one exception: light `--err` on
`--err-soft` is 4.38:1.

### Sidebar (follows the theme, sits directly on `--canvas`)
| Token | Light | Dark |
|---|---|---|
| `--side-text` | `#3f3f46` | `#c4c4cc` |
| `--side-text-2` (section labels, icons) | `#71717a` | `#85858f` |
| `--side-active` | `#ffffff` | `#17171b` |
| `--side-hover` | `#ebebee` | `#141418` |

The active item also gets a 1px border, `--shadow-1` and an `--accent` icon.

### Code / terminal surfaces (dark in both themes)
`--code-bg #0c0c0e` (dark `#070709`), `--code-bg-2 #141417` (dark `#0e0e11`), `--code-line #232328` (dark `#1d1d22`),
`--code-text #e4e4e7`, `--code-muted #8b8b94`, `--code-accent #34d399` (`$`/`#` prompt), `--code-api #c4b5fd` on
`--code-api-bg #120f22` (internal API), `--code-err #fca5a5`, `--code-hl #fbbf24` (highlighted lines, e.g. UFW chains in
`nft list ruleset`). xterm.js: `--term-bg #0c0c0e` (dark `#070709`), `--term-fg #e4e4e7`, `--term-cursor #34d399`,
`--term-sel #1f3b32`.

### Charts
Series order: `--chart-1` emerald `#10b981`/`#34d399`, `--chart-2` indigo `#6366f1`/`#818cf8`,
`--chart-3` amber `#f59e0b`/`#fbbf24`, `--chart-4` pink `#ec4899`/`#f472b6`.
Grid `--chart-grid` `#efeff2`/`#1d1d22` (very low contrast), axis labels `--text-3`. Lines 2px (sparklines 1.5px), rounded
joins, area fill = series color fading 33% → 0%. Hover: vertical crosshair + tooltip card (`--bg-elev`,
`--border`). Legends always present for multi-series charts (color + text).

## 3. Typography
Fonts are bundled in `lac/static/vendor/fonts/` (CSP is `self`, the tool must work offline): Pretendard Variable and
JetBrains Mono (400, 600).
`--font-sans: "Pretendard Variable", "Pretendard", "Noto Sans CJK KR", system-ui, -apple-system, "Segoe UI", sans-serif`
`--font-mono: "JetBrains Mono", "D2Coding", "Ubuntu Mono", ui-monospace, Menlo, Consolas, monospace`

| Role | Size / weight / line-height |
|---|---|
| Page title (h1) | 26px / 700 / 1.2, letter-spacing −.028em (22px at ≤ 860px) |
| Card title (h3) | 14px / 650 |
| Body | 14px / 400 / 1.5 (dense admin standard) |
| Tables, inputs, buttons | 13.5px |
| Secondary | 13px |
| Caption, badges, table headers | 12px (badges and table headers 600) |
| Sidebar section label | 11px / 650, letter-spacing .02em |
| Stat value | 30px / 700, tabular numbers |
| Code | 12.5px mono, 1.55 (commands) / 1.6 (blocks) |

Numbers in tables, stats and charts use `font-variant-numeric: tabular-nums`.

## 4. Space, radius, elevation, motion
- **Spacing (4px grid):** 4 · 8 · 12 · 16 · 20 · 24 · 32. Page padding 28/32px desktop, 18/16px narrow.
  Card padding 16px; card header min-height 48px with 16px side padding; gaps between cards 16px.
- **Radius:** `--radius-xs 5px`, `--radius-sm 7px` (inputs, buttons), `--radius 10px` (cards, panels, toasts),
  `--radius-lg 14px` (content panel, modals, drawers); badges and chips 6px.
- **Elevation:** prefer borders. `--shadow-1` (buttons, inputs, content panel: barely there; cards have none),
  `--shadow-2` (medium), `--shadow-3` (modal, drawer, palette, toast). Dark theme uses darker, tighter shadows plus borders.
- **Motion:** `--ease: cubic-bezier(.2,.8,.2,1)`; micro `--t-fast` 120ms (hover, press), enter `--t-enter` 200ms (modal,
  drawer, toast); closing is immediate. Enter animations use only opacity/transform. `prefers-reduced-motion: reduce`
  cuts all animations and transitions to .01ms.

## 5. Layout
- App grid: sidebar 248px (collapsible to a 64px icon rail on desktop, persisted in `localStorage`
  `lac.nav`) beside an inset content panel (8px margin, `--radius-lg`) with a 52px topbar, scrolling main area and
  32px status bar (last command, user@host, bind address).
- ≤ 860px: sidebar becomes a 280px off-canvas drawer with a backdrop; closes on navigation, backdrop click
  and Esc. Grids collapse to one column; tables scroll horizontally inside their card.
- Breakpoints: 1280 (dashboard stacks), 1200 (4→2 columns, side panels stack), 1080 (action sheet single column, login
  artwork hidden), 980 (3→2), 860 (mobile).

## 6. Components
| Component | Rules |
|---|---|
| **Buttons** | 34px (sm 28px). Primary = `--ink` fill; default = outlined neutral; ghost = no border; `danger` = red text, solid red when the action has a retype guard (disabled until the name matches) or in a dangerous confirm box; icon-only buttons always have `title`/`aria-label`. Pressed state scales to .98. Disabled 45% opacity, `not-allowed`. |
| **Inputs** | 36px (32px in table toolbars), 1px `--border-strong`, focus = accent border + 3px `--focus-ring`. Labels always visible above (never placeholder-only); help text below in `--text-3`; error text below in `--err`. |
| **Cards** | `--bg-elev`, 1px border, `--radius`, no shadow. Header: title with icon in `--text-3`, actions right. |
| **Stat tile** | label (13px, icon), value 30px tabular, foot caption, sparkline across the bottom edge in series color or a 76px ring gauge. |
| **Tables** | sticky header in `--bg-elev`, 12px semibold `--text-3` headers, 13.5px rows, row hover `--bg-hover`, selected `--bg-active` with accent left bar, numeric columns right-aligned tabular. Toolbar (search, filters) above; footer with counts below. |
| **Badges / chips** | 6px radius, 12px semibold. Status badges = `--bg-elev` + border + neutral text with a colored dot or icon. Chips for group membership (primary = `--ink` fill). |
| **Tabs** | underline tabs, 2px `--ink` indicator, icon (accent when active) + label. |
| **Modal** | `--radius-lg`, `--shadow-3`, max-width 600, 980 (wide) or 1180 (xwide); header, scrollable body, footer. Backdrop blur 4px. Actions open as a full-height right-side sheet (max 1060px): form left, dark live console right. Esc closes; focus moves to first field. |
| **Drawer** | right side, 560px, inset 8px, same header/body/footer structure as modal. |
| **Toast** | bottom-right stack, `--ink` background, status-colored icon + title + message, auto-dismiss 4.2s. |
| **Result banner** | `--bg-elev` card with a 3px left status bar + 40px soft status icon tile + title "Action — status" + message + meta (duration · audit # · via helper). |
| **GUI-CLI panel** | `.cli-panel` well with uppercase section labels. `.cmd` = dark code line with prompt glyph and copy button; `.cmd.api` violet-tinted with `API` prompt; `.cmd.edu` dashed outline = educational, not executed. Executed steps (`.step`) show exit-code badge, privilege badge, stdin note, collapsible output. Verification list (`.check`) uses round status icons. |
| **Guards** | `warn`/`confirm` amber callout, `retype`/`deny` red callout; confirm adds a checkbox, retype an input. |
| **Empty state** | 22px icon in a bordered 12px-radius tile, one line of text, optional hint. |
| **Loading** | spinner + text centered; keep layout height to avoid shift. |
| **Error page** | card with alert icon, message and the stack in a plain code well. |
| **Sidebar** | logo, host + OS card, search trigger (Ctrl K), 11px section labels, items 32px tall, active = `--side-active` + border + accent icon; footer with user, theme and sign out. |
| **Topbar** | sidebar toggle, breadcrumb, helper status badge (green ready / amber outdated / magenta "permission required"), activity (CLI history), language. |
| **Terminal** | dark card with title bar (user@host, status badge, close), xterm themed from `--term-*`. |

## 7. Accessibility checklist
- Text contrast ≥ 4.5:1 (captions included); large text/icons ≥ 3:1.
- Focus: `:focus-visible` ring on every interactive element (buttons, links, inputs, tabs, nav, rows with
  actions); never `outline: none` without a replacement.
- Icons that carry meaning have adjacent text or `title`; decorative SVGs are `aria-hidden`.
- Hit targets: 28px small buttons (dense tables), 34px default buttons. Smaller today: copy buttons and the language
  toggle (26px), chip remove buttons (18px).
- Status never by color alone (icon/text + color).
- `prefers-reduced-motion` honored; no auto-playing motion except live charts (data, not decoration).

## 8. Do / Don't
- Do use tokens; add a new token (both themes) before introducing a new color.
- Do keep all visible text in i18n (`t()` / `addStrings`), both ko and en.
- Don't use emoji as icons; use the inline SVG set in `ui.js`.
- Don't use gradients or glow except the dashboard hero, the login artwork, the user avatar, loading skeletons, chart
  area fills and the active diagram box.
- Don't hide the executed command behind a click: the GUI-CLI link is the product's core value.
