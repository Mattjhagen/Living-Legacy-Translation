#!/bin/sh
# Put the five tradition subdomains live through a Cloudflare Tunnel.
#
#   sh scripts/tunnel/setup.sh            # needs `cloudflared login` first
#   CLOUDFLARE_TUNNEL_TOKEN=... sh ...    # token from the Cloudflare dashboard
#
# What it does:
#   1. starts the hostname router on 127.0.0.1:8080
#   2. runs the tunnel, or creates it and adds the wildcard DNS record
#
# Run from the repository root. Nothing secret is written into the repository.
set -eu

cd "$(dirname "$0")/../.."
CF="${CLOUDFLARED:-$HOME/.local/bin/cloudflared}"
TUNNEL_NAME="${TUNNEL_NAME:-rooted-apologetics}"
PORT="${PORT:-8080}"
PIDFILE="/tmp/rooted-sections.pid"
LOG="/tmp/rooted-sections.log"

[ -x "$CF" ] || { echo "cloudflared not found at $CF"; exit 1; }

# 1. hostname router
if [ -f "$PIDFILE" ] && kill -0 "$(cat "$PIDFILE")" 2>/dev/null; then
  echo "router already running on port $PORT (pid $(cat "$PIDFILE"))"
else
  nohup python3 scripts/serve_sections.py --port "$PORT" >"$LOG" 2>&1 &
  echo $! >"$PIDFILE"
  sleep 1
  echo "router started on port $PORT (pid $(cat "$PIDFILE")); log: $LOG"
fi

# 2. tunnel
if [ -n "${CLOUDFLARE_TUNNEL_TOKEN:-}" ]; then
  echo "starting tunnel with the dashboard token"
  exec "$CF" tunnel --no-autoupdate run --token "$CLOUDFLARE_TUNNEL_TOKEN"
fi

if [ ! -f "$HOME/.cloudflared/cert.pem" ]; then
  cat >&2 <<'MSG'
No Cloudflare credential found.

Choose one:
  A) cloudflared login                       # opens the Cloudflare login page
     then: sh scripts/tunnel/setup.sh
  B) create a tunnel in the Cloudflare dashboard (Networks > Tunnels) and run:
     CLOUDFLARE_TUNNEL_TOKEN=<token> sh scripts/tunnel/setup.sh

The token must come from the session environment. Do not commit it.
MSG
  exit 2
fi

if ! "$CF" tunnel list 2>/dev/null | awk '{print $2}' | grep -qx "$TUNNEL_NAME"; then
  echo "creating tunnel $TUNNEL_NAME"
  "$CF" tunnel create "$TUNNEL_NAME"
fi

TUNNEL_ID=$("$CF" tunnel list 2>/dev/null | awk -v n="$TUNNEL_NAME" '$2==n {print $1}')
[ -n "$TUNNEL_ID" ] || { echo "could not read the tunnel id"; exit 1; }

sed "s|/home/USER/.cloudflared/TUNNEL-ID.json|$HOME/.cloudflared/$TUNNEL_ID.json|; s|^tunnel: .*|tunnel: $TUNNEL_NAME|" \
  scripts/tunnel/config.yml >"$HOME/.cloudflared/config.yml"

# Wildcard DNS: every *.rootedapp.space name without its own record reaches the tunnel.
"$CF" tunnel route dns --overwrite-dns "$TUNNEL_NAME" "*.rootedapp.space" || true

echo "starting tunnel $TUNNEL_NAME ($TUNNEL_ID)"
exec "$CF" tunnel --no-autoupdate --config "$HOME/.cloudflared/config.yml" run "$TUNNEL_NAME"
