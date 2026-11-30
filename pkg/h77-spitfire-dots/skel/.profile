# hybrid-d77 :: launch spitfire automatically on the first virtual terminal.
#
# Same approach as the sway and niri variants: no greeter, plain getty
# login, /etc/issue documents the credentials. spitfire-session (from the
# spitfire package) starts spitfire inside dbus-run-session, sets
# XDG_CURRENT_DESKTOP=spitfire for the portals and logs to
# ~/.local/state/spitfire/session.log.
if [ -z "$WAYLAND_DISPLAY" ] && [ -z "$DISPLAY" ] && [ "$(tty)" = "/dev/tty1" ]; then
	exec spitfire-session
fi
