# Design token reference

Create `src/styles/tokens.css` with these groups. Names are fixed so later edits and shared classes can rely on them. Values below are defaults. Replace color values with the app's own palette.

## Color (by role, not by hue)

```css
:root {
  --color-bg: #f8fafc;            /* app background */
  --color-surface: #ffffff;       /* cards, sidebar */
  --color-surface-muted: #f1f5f9; /* hover rows, subtle fills */
  --color-border: #e2e8f0;
  --color-text: #0f172a;
  --color-text-muted: #64748b;
  --color-accent: #2563eb;        /* one accent: active nav, primary buttons, links */
  --color-accent-soft: #eff6ff;   /* active nav background */
  --color-success: #16a34a;
  --color-info: #2563eb;
  --color-warning: #ca8a04;
  --color-danger: #dc2626;
}
```

Derive the values from the colors the app already uses most. Count hex values in the styles to find the real palette.

## Spacing (4px base)

```css
:root {
  --space-1: 4px;  --space-2: 8px;  --space-3: 12px; --space-4: 16px;
  --space-5: 24px; --space-6: 32px; --space-7: 48px; --space-8: 64px;
  --page-padding: var(--space-6);
}
```

Related elements sit 4 to 12px apart, separate blocks 24 to 32px apart.

## Shape and depth

```css
:root {
  --radius-sm: 6px; --radius-md: 8px; --radius-lg: 12px;
  --shadow-sm: 0 1px 2px rgb(15 23 42 / 0.06);
  --shadow-md: 0 4px 12px rgb(15 23 42 / 0.08);
  --shadow-lg: 0 12px 32px rgb(15 23 42 / 0.12);
}
```

## Type

```css
:root {
  --font-sans: <the app's existing font stack>;
  --text-xs: 12px; --text-sm: 13px; --text-base: 14px;
  --text-lg: 16px; --text-xl: 20px; --text-2xl: 24px;
  --weight-normal: 400; --weight-medium: 500; --weight-semibold: 600;
}
```

Page titles use `--text-2xl` semibold, section titles `--text-lg` semibold, body `--text-base`, table headers `--text-xs` uppercase muted.

## Layout and motion

```css
:root {
  --sidebar-width: 248px;
  --sidebar-width-collapsed: 72px;
  --content-max-width: 1280px;
  --duration-fast: 150ms; --duration-normal: 240ms;
  --ease-out: cubic-bezier(0.16, 1, 0.3, 1);
}
@media (prefers-reduced-motion: reduce) {
  :root { --duration-fast: 0ms; --duration-normal: 0ms; }
}
```

## Applying tokens

Replace hardcoded values in the shared styles first (root layout, page header, card, table, badge, buttons, form controls). Map existing greys to the nearest role token instead of keeping near-duplicates. Do not mass-replace inside chart components.
