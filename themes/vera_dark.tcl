ttk::style theme create vera_dark -parent clam -settings {
    ttk::style configure . -font {Sans 10} -background #0d1117 -foreground #e6edf3
    ttk::style configure TFrame -background #0d1117
    ttk::style configure TLabel -background #0d1117 -foreground #e6edf3
    ttk::style configure Bold.TLabel -font {Sans 10 bold}
    ttk::style configure Muted.TLabel -font {Sans 8} -foreground #8b949e
    ttk::style configure Version.TLabel -foreground #58a6ff -font {Sans 10 bold}
    ttk::style configure PlanWarn.TLabel -foreground #d29922 -font {Sans 9 bold}
    ttk::style configure PlanOk.TLabel -foreground #3fb950 -font {Sans 9 bold}

    ttk::style configure TLabelframe -background #0d1117 -bordercolor #30363d -relief solid
    ttk::style configure TLabelframe.Label -background #0d1117 -foreground #e6edf3 -font {Sans 9 bold}

    ttk::style configure TButton -padding {10 5} -background #21262d -foreground #c9d1d9 -bordercolor #30363d
    ttk::style map TButton -background {active #30363d pressed #484f58}

    ttk::style configure Push.TButton -padding {12 7} -background #238636 -foreground #ffffff -font {Sans 10 bold} -bordercolor #2ea043
    ttk::style map Push.TButton -background {active #2ea043 pressed #196c2e}

    ttk::style configure Pull.TButton -padding {12 7} -background #1f6feb -foreground #ffffff -font {Sans 10 bold} -bordercolor #388bfd
    ttk::style map Pull.TButton -background {active #388bfd pressed #1158c7}

    ttk::style configure TEntry -fieldbackground #161b22 -foreground #e6edf3 -padding 4
    ttk::style configure TCombobox -fieldbackground #161b22 -foreground #e6edf3 -padding 4
}

set ::vera_text_colors(log_bg) "#010409"
set ::vera_text_colors(log_fg) "#e6edf3"
set ::vera_text_colors(log_themed_bg) "#161b22"
set ::vera_text_colors(log_themed_fg) "#e6edf3"
set ::vera_text_colors(notes_bg) "#161b22"
set ::vera_text_colors(notes_fg) "#e6edf3"
set ::vera_text_colors(notes_insert) "#e6edf3"

