---
name: vue-saas-redesign
description: Redesign a Vue 3 app's UI into a modern SaaS style with a vertical navigation sidebar on the left instead of a top nav bar, consistent spacing from design tokens, and a polished professional look. Use this whenever the user asks to restyle, modernize, or refresh a Vue 3 interface, move navigation to a sidebar, add a left nav, make a dashboard look like a SaaS product, clean up inconsistent spacing or styling, or introduce design tokens, even if they never say "SaaS" or "sidebar".
---

# Vue 3 SaaS redesign

Turn an existing Vue 3 + vue-router app into a SaaS-style interface: left sidebar navigation, a consistent token-driven look, and uniform page structure. The goal is a restyle, not a rewrite. Routes, data loading, state, i18n and charts must keep working exactly as before.

## Ground rules

- **Keep the app's own palette and fonts.** Read what the app already uses and promote it into tokens. Do not swap in a new brand. If the app has no coherent palette, pick a neutral slate base with one accent and tell the user what you chose.
- **Follow the project's own rules first.** Read the project and client CLAUDE.md files before editing. If they require delegating `.vue` edits to a subagent, or ban emojis, or name a design system, obey that. Those rules beat anything in this skill.
- **Change the shell and shared styles, not every view.** Most consistency comes from tokens plus the global classes (page header, card, table, badge, button). Touch an individual view only for layout problems that the shared styles cannot fix.
- **Do not add dependencies** (icon packs, UI kits, CSS frameworks) unless the project already uses them. Draw icons as small inline SVGs.
- **Keep every existing feature.** Whatever lived in the top bar (filters, language switcher, profile menu, notifications) needs a new home, not a deletion.

## Workflow

### 1. Survey
Find and read, without editing:
- The root layout (usually `src/App.vue`) and how the current top nav is built.
- `router` setup, so nav items come from real routes.
- Global styles and where colors, spacing, radii and shadows are hardcoded. Run a quick count of hex colors and `px` values to see how scattered they are.
- i18n setup (how labels are translated), charts (library or hand-drawn SVG), and shared components (filters, menus, modals).
- Existing design rules in CLAUDE.md or docs.

Write a short summary of what you found and the palette you will tokenize. Show it to the user if anything is ambiguous.

### 2. Create design tokens
Create `src/styles/tokens.css` as CSS custom properties and import it once in the app entry. Use `references/tokens.md` for the scale and naming. Spacing uses a 4px base, radii and shadows come in 3 sizes, text sizes come from one type scale. Colors are the app's existing palette, named by role (surface, border, text, accent, status colors) rather than by hue. Add a dark theme block only if the app already has dark mode.

### 3. Build the sidebar shell
Follow `references/sidebar-spec.md`. In short:
- New `AppSidebar.vue` with brand area, nav items generated from the existing routes and translated with the app's own i18n function, and a footer area for profile and language controls.
- Active state from the current route, collapsible to an icon rail on desktop, off-canvas drawer with a menu button below about 768px.
- Replace the old horizontal nav in the root layout with a two-column shell: sidebar on the left, content area on the right with a slim header that holds the page title and the former top-bar controls (for example the filter bar).
- Persist the collapsed state in `localStorage`, wrapped in try/catch so a blocked storage does not break the app.

### 4. Make the pages consistent
Update the shared classes so every view picks up the new look:
- Page header: title, short description, optional actions, same spacing everywhere.
- Content sits in a max-width container with one page padding token.
- Cards, tables, badges, form controls and buttons share radius, border, shadow and padding tokens. Buttons get designed hover, focus-visible and disabled states.
- Replace hardcoded colors and spacing in the shared styles with tokens. Leave chart internals alone unless a hardcoded color clashes badly.

### 5. Accessibility and motion
Sidebar is a `<nav aria-label>`, current page uses `aria-current="page"`, the collapse and drawer toggles use `aria-expanded` and `aria-controls`, Escape closes the drawer, focus returns to the toggle, and focus rings stay visible. Animate only `transform` and `opacity`, and honor `prefers-reduced-motion`.

### 6. Verify
- Run the project's build and fix errors.
- Run `python3 .claude/skills/vue-saas-redesign/scripts/check_redesign.py <client-dir>` for quick static checks (tokens file, sidebar present, emoji scan, hardcoded color count).
- Start the dev server and take screenshots at 1440, 1024, 768 and 375 px widths of at least two different pages. Check the collapsed rail, the mobile drawer, long labels, and a second language if the app has one. Fix overflow and clipping before reporting.

### 7. Report
Tell the user which files were added and changed, the tokens you derived and from where, anything you could not verify, and anything you left alone on purpose (for example views with heavy bespoke styling).

## Common mistakes
- Hand-writing a nav list that drifts from the router. Generate it from route definitions or one shared array.
- Fixed `100vh` shells that clip content on mobile browsers. Use `100dvh` with a fallback.
- Putting the sidebar inside the scrolling area, so it scrolls away. The sidebar is sticky or fixed and the content area scrolls.
- Forgetting the page title and filter controls when the top bar is removed.
- Uniform padding everywhere. Use the scale to make related things close and separate things far.
