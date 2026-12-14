# Custom Tcl/ttk Themes

VERA separates all visual styling from Python UI widgets using native Tcl `ttk` theme files stored in `themes/`.

## Built-in Themes & Adaptive Selector

- **`themes/vera_light.tcl`:** Default light theme.
- **`themes/vera_dark.tcl`:** Dark theme.
- **Adaptive Top-Bar Control:** When exactly two valid themes exist in `themes/`, the top bar displays a one-click `☀ / 🌙` toggle button. Adding a third `.tcl` file (or having an invalid file) automatically switches the button to a validation dropdown menu with hover error tooltips.
- **Classic Log Toggle:** Use the `Classic: ON/OFF` button in the Operation Log header to switch between the dark terminal view and active theme colors.

## Creating a Custom Theme

1. Create a new file in `themes/`, for example `themes/ocean.tcl`.
2. Register a `ttk` theme whose name **matches the filename stem** (`ocean`):

```tcl
ttk::style theme create ocean -parent clam -settings {
    ttk::style configure . -font {Sans 10} -background #eef6f9 -foreground #102a43
    ttk::style configure TFrame -background #eef6f9
    ttk::style configure TLabel -background #eef6f9 -foreground #102a43
    ttk::style configure Bold.TLabel -font {Sans 10 bold}
    ttk::style configure Muted.TLabel -font {Sans 8} -foreground #486581
    ttk::style configure Version.TLabel -foreground #0b69a3 -font {Sans 10 bold}
    ttk::style configure PlanWarn.TLabel -foreground #b45309 -font {Sans 9 bold}
    ttk::style configure PlanOk.TLabel -foreground #15803d -font {Sans 9 bold}

    ttk::style configure TLabelframe -background #eef6f9 -bordercolor #bcccdc -relief solid
    ttk::style configure TLabelframe.Label -background #eef6f9 -foreground #102a43 -font {Sans 9 bold}

    ttk::style configure TButton -padding {10 5} -background #d9e2ec -foreground #102a43
    ttk::style map TButton -background {active #bcccdc pressed #9fb3c8}

    ttk::style configure Push.TButton -padding {12 7} -background #15803d -foreground #ffffff -font {Sans 10 bold}
    ttk::style map Push.TButton -background {active #166534 pressed #14532d}

    ttk::style configure Pull.TButton -padding {12 7} -background #0b69a3 -foreground #ffffff -font {Sans 10 bold}
    ttk::style map Pull.TButton -background {active #035388 pressed #003e6b}

    ttk::style configure TEntry -fieldbackground #ffffff -foreground #102a43 -padding 4
    ttk::style configure TCombobox -fieldbackground #ffffff -foreground #102a43 -padding 4
}

set ::vera_text_colors(log_bg) "#102a43"
set ::vera_text_colors(log_fg) "#f0f4f8"
set ::vera_text_colors(log_themed_bg) "#ffffff"
set ::vera_text_colors(log_themed_fg) "#102a43"
set ::vera_text_colors(notes_bg) "#ffffff"
set ::vera_text_colors(notes_fg) "#102a43"
set ::vera_text_colors(notes_insert) "#102a43"
```

## Sandbox Validation Rules

Before loading any theme, `ThemeValidator` executes the file inside an isolated `tk.Tcl()` interpreter:

- Empty files or syntax errors are rejected without affecting the running UI.
- Missing `ttk::style theme create <filename>` blocks activation.
- If `themes/` is missing or contains no valid files, VERA safely falls back to the system `clam` / default `ttk` theme.

