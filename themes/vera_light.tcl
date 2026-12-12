ttk::style theme create vera_light -parent clam -settings {
    ttk::style configure . -font {Sans 10} -background #f6f8fa -foreground #1f2328
    ttk::style configure TFrame -background #f6f8fa
    ttk::style configure TLabel -background #f6f8fa -foreground #1f2328
    ttk::style configure Bold.TLabel -font {Sans 10 bold}
    ttk::style configure Muted.TLabel -font {Sans 8} -foreground #57606a
    ttk::style configure Version.TLabel -foreground #0969da -font {Sans 10 bold}
    ttk::style configure PlanWarn.TLabel -foreground #9a6700 -font {Sans 9 bold}
    ttk::style configure PlanOk.TLabel -foreground #1a7f37 -font {Sans 9 bold}

    ttk::style configure TLabelframe -background #f6f8fa -bordercolor #d0d7de -relief solid
    ttk::style configure TLabelframe.Label -background #f6f8fa -foreground #1f2328 -font {Sans 9 bold}

    ttk::style configure TButton -padding {10 5} -background #eaeef2 -foreground #1f2328 -bordercolor #d0d7de
    ttk::style map TButton -background {active #dce2e8 pressed #d0d7de}

    ttk::style configure Push.TButton -padding {12 7} -background #1f883d -foreground #ffffff -font {Sans 10 bold} -bordercolor #1a7f37
    ttk::style map Push.TButton -background {active #1a7f37 pressed #116329}

    ttk::style configure Pull.TButton -padding {12 7} -background #0969da -foreground #ffffff -font {Sans 10 bold} -bordercolor #0550ae
    ttk::style map Pull.TButton -background {active #0550ae pressed #033d8b}

    ttk::style configure TEntry -fieldbackground #ffffff -foreground #1f2328 -padding 4
    ttk::style configure TCombobox -fieldbackground #ffffff -foreground #1f2328 -padding 4
}

set ::vera_text_colors(log_bg) "#18181c"
set ::vera_text_colors(log_fg) "#e6edf3"
set ::vera_text_colors(log_themed_bg) "#ffffff"
set ::vera_text_colors(log_themed_fg) "#1f2328"
set ::vera_text_colors(notes_bg) "#ffffff"
set ::vera_text_colors(notes_fg) "#1f2328"
set ::vera_text_colors(notes_insert) "#1f2328"
