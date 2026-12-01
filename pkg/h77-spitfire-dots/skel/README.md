## Hello

Thank you for trying hybrid-d77 (Chimera Linux + spitfire + pmMac, dinit
init).

  user: anon     password: chimera
  root: root     password: chimera

This ISO uses spitfire, our own tiling Wayland compositor, together with
pmMac, a Quickshell desktop shell with a dock, a top bar, application
search, a control center, a wallpaper picker and a lock screen.

pmMac Files, the first app in the dock, is pmMac's file manager. The colored
orb at the right of the top bar opens an assistant that needs Ollama, which
Chimera doesn't package, so it only says that Ollama is not running.

Use this menu to install hybrid-d77 to disk, or to update its own
packages once installed -- "Install hybrid-d77 to disk" and "Update
hybrid-d77 packages" below.

## Keybinds

super + t or super + return -> terminal (Alacritty)

super + space or super + ctrl + space -> application search

super + a or super + ctrl + shift + c -> control center

super + y or super + ctrl + w -> wallpaper picker

super + x or super + ctrl + s -> session menu

super + alt + l -> lock screen

super + d, super + tab or super + ctrl + o -> overview

super + q -> close window

super + shift + f -> fullscreen (spitfire 0.10+)

super + shift + / -> show the hotkeys (spitfire 0.10+)

super + left/right (or j/k) -> focus the previous/next window

super + shift + left/right (or h/l) -> move the window back/forward

alt + tab -> next window

super + f -> maximize the column, and back (paper layout)

super + w or super + shift + space -> cycle layouts (tile, fibonacci, monocle,
paper, floating)

super + ctrl + t / super + ctrl + f -> tile / fibonacci layout

super + ctrl + m -> monocle layout (one window at a time)

super + shift + t -> floating layout

super + ctrl + p -> paper (scrolling) layout; super + r -> column width there

super + l / super + h (or = / -) -> wider/narrower main area

super + 1..9 -> workspace; super + shift + 1..9 -> move the window there

super + shift + e -> logout

super + shift + r -> reload the configuration

print -> region screenshot

ctrl + print -> full screen screenshot

alt + print -> window screenshot

super + shift + 3 / 4 / 5 -> screenshot of the screen, a selection, or the
screenshot toolbar

volume/brightness keys -> handled by pmMac

## Dock

Click a dock icon to launch or focus the app; click the focused app again to
hide (minimize) its windows. Right-click an icon to pick a window or pin/unpin
the app.

## spitfire and pmMac tweaks

Key bindings, autostart, layouts and window rules live in
~/.config/spitfire/config.lua. The keyboard is US; change
`spitfire.keyboard` there for another layout. pmMac's own shortcuts come from
/usr/share/quickshell/pmmac/spitfire-pmmac.lua and its window look (rounded
corners, shadows, blur) from /usr/share/quickshell/pmmac/colours-pmMac.lua,
both loaded at the end of config.lua; settings written after them win.

Workspaces start in the paper (scrolling) layout, as on Niri; set
`spitfire.layout.default` in config.lua to "tile", "monocle" or another
layout to change that.

Wallpapers are picked from ~/Wallpaper; the first login starts with
wall_macos2.jpg. Dock pins, the wallpaper folder,
opacity, blur and dock behaviour are set in
/usr/share/quickshell/pmmac/Settings.qml.
