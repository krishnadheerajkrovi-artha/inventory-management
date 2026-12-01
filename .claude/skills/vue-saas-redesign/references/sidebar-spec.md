# Sidebar and shell spec

## Layout

```
+----------+--------------------------------------------+
| Sidebar  | Header: page title | controls (filters...) |
| brand    +--------------------------------------------+
| nav      | Content (max-width container, page padding)|
| ...      |                                            |
| footer   |                                            |
+----------+--------------------------------------------+
```

- Shell is a CSS grid: `grid-template-columns: var(--sidebar-width) 1fr`. Collapsed uses `--sidebar-width-collapsed`.
- Sidebar is `position: sticky; top: 0; height: 100dvh` (fallback `100vh`) with its own overflow. Only the content column scrolls with the page.
- Below 768px the grid becomes one column and the sidebar becomes a drawer.

## Sidebar parts

1. **Brand**: logo mark or initials plus app name. App name hides when collapsed.
2. **Nav list**: one item per route, in the same order as the old top nav. Each item has an inline SVG icon (20px, stroke 1.75, `currentColor`) and a translated label. When collapsed, show only the icon and expose the label through `title` and `aria-label`.
3. **Footer**: profile menu and language switcher, moved from the old top bar. Keep their existing components and behavior.
4. **Collapse toggle**: button at the bottom or next to the brand.

Generate items from one array (path, i18n key, icon) so it cannot drift from the router. Use the app's translation function for labels. Use `router-link` and let the route decide the active state.

## States

| State | Style |
|---|---|
| Default | muted text, transparent background |
| Hover | `--color-surface-muted` background, text color |
| Active | `--color-accent-soft` background, `--color-accent` text, 3px accent bar on the left edge |
| Focus-visible | 2px accent outline with offset, never removed |

## Collapse behavior

- Width transition uses `transform` or grid column changes with `--duration-normal`. If animating width causes layout jank, switch instantly rather than animating layout properties.
- Store the choice under one key in `localStorage`. Wrap reads and writes in try/catch and default to expanded.

## Mobile drawer (under 768px)

- Sidebar is off-canvas (`transform: translateX(-100%)`) and slides in over a dim overlay.
- A menu button sits in the content header. It has `aria-expanded` and `aria-controls`.
- Close on overlay click, Escape, and route change. Return focus to the menu button on close.
- Lock body scroll while open.

## Content header

Page title (from route or the view's own title), then the controls that used to live in the top bar, such as a filter bar. On small screens controls wrap below the title. Keep one header height token so pages do not jump.

## Accessibility checklist

- `<nav aria-label="Main">` around the list, `aria-current="page"` on the active link.
- Collapsed icon-only items still have accessible names.
- Everything reachable and operable by keyboard, with a logical tab order (menu button, nav, content).
- Text contrast at least 4.5:1 for body and 3:1 for large text and icons.
