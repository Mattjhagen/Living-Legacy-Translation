#!/bin/sh
# One-shot install for the R510 box: serve the apologetics sections and expose
# them as *.rootedapp.space through a Cloudflare Tunnel.
#
#   curl -fsSL https://raw.githubusercontent.com/Mattjhagen/Living-Legacy-Translation/main/scripts/tunnel/install-r510.sh | sh
#
# or, from a checkout:  sh scripts/tunnel/install-r510.sh
#
# Optional environment:
#   REPO_DIR=~/rooted-apologetics   where the site lives
#   PORT=8080                       local port
#   SKIP_TUNNEL=1                   only install and start the local server
#   CLOUDFLARE_TUNNEL_TOKEN=...     run the tunnel without `cloudflared login`
set -eu

REPO_URL="${REPO_URL:-https://github.com/Mattjhagen/Living-Legacy-Translation.git}"
REPO_DIR="${REPO_DIR:-$HOME/rooted-apologetics}"
PORT="${PORT:-8080}"
CF="$HOME/.local/bin/cloudflared"

say() { printf '%s\n' "$*"; }

# 1. tools
command -v git >/dev/null || { say "git is required"; exit 1; }
command -v python3 >/dev/null || { say "python3 is required"; exit 1; }

if [ ! -x "$CF" ]; then
  if command -v cloudflared >/dev/null; then
    CF=$(command -v cloudflared)
  else
    say "installing cloudflared into $HOME/.local/bin"
    mkdir -p "$HOME/.local/bin"
    arch=$(uname -m)
    case "$arch" in
      x86_64|amd64) asset=cloudflared-linux-amd64 ;;
      aarch64|arm64) asset=cloudflared-linux-arm64 ;;
      armv7l) asset=cloudflared-linux-arm ;;
      *) say "unsupported architecture: $arch"; exit 1 ;;
    esac
    curl -fsSL -o "$CF" "https://github.com/cloudflare/cloudflared/releases/latest/download/$asset"
    chmod +x "$CF"
  fi
fi
say "cloudflared: $CF ($("$CF" --version 2>/dev/null | head -1))"

# 2. site
if [ -d "$REPO_DIR/.git" ]; then
  say "updating $REPO_DIR"
  git -C "$REPO_DIR" fetch --depth 1 origin main
  git -C "$REPO_DIR" reset --hard origin/main
else
  say "cloning into $REPO_DIR"
  git clone --depth 1 "$REPO_URL" "$REPO_DIR"
fi

# 3. local server
PIDFILE="$HOME/.rooted-sections.pid"
if [ -f "$PIDFILE" ] && kill -0 "$(cat "$PIDFILE")" 2>/dev/null; then
  kill "$(cat "$PIDFILE")" || true
  sleep 1
fi
cd "$REPO_DIR"
nohup python3 scripts/serve_sections.py --port "$PORT" >"$HOME/rooted-sections.log" 2>&1 &
echo $! >"$PIDFILE"
sleep 1
if curl -fsS -m 5 -H "Host: catholic.rootedapp.space" "http://127.0.0.1:$PORT/" >/dev/null; then
  say "server is up on port $PORT (pid $(cat "$PIDFILE"), log $HOME/rooted-sections.log)"
else
  say "server did not answer; see $HOME/rooted-sections.log"; exit 1
fi

# 4. keep it running after logout, when systemd is available
if command -v systemctl >/dev/null && [ "$(ps -p 1 -o comm= 2>/dev/null)" = "systemd" ]; then
  UNIT="$HOME/.config/systemd/user/rooted-sections.service"
  mkdir -p "$(dirname "$UNIT")"
  cat >"$UNIT" <<EOF
[Unit]
Description=Rooted Apologetics sections
After=network-online.target

[Service]
WorkingDirectory=$REPO_DIR
ExecStart=/usr/bin/python3 $REPO_DIR/scripts/serve_sections.py --port $PORT
Restart=always

[Install]
WantedBy=default.target
EOF
  systemctl --user daemon-reload || true
  systemctl --user enable --now rooted-sections.service || true
  say "systemd user service installed: rooted-sections.service"
fi

if [ "${SKIP_TUNNEL:-0}" = "1" ]; then
  say "SKIP_TUNNEL=1: stopping before the tunnel"
  exit 0
fi

# 5. tunnel
say "starting the tunnel"
TUNNEL_NAME="${TUNNEL_NAME:-rooted-apologetics}"

if [ -n "${CLOUDFLARE_TUNNEL_TOKEN:-}" ]; then
  say "using the dashboard token; the public hostnames are set in the dashboard"
  exec "$CF" tunnel --no-autoupdate run --token "$CLOUDFLARE_TUNNEL_TOKEN"
fi

if [ ! -f "$HOME/.cloudflared/cert.pem" ]; then
  say ""
  say "One step left: authorise cloudflared for your Cloudflare account, then run this again."
  say "  $CF tunnel login"
  say ""
  say "It prints a link. Open it in a browser, pick rootedapp.space, and the certificate is saved."
  say "Then: sh $REPO_DIR/scripts/tunnel/install-r510.sh"
  exit 2
fi

if ! "$CF" tunnel list 2>/dev/null | awk '{print $2}' | grep -qx "$TUNNEL_NAME"; then
  say "creating tunnel $TUNNEL_NAME"
  "$CF" tunnel create "$TUNNEL_NAME"
fi
TUNNEL_ID=$("$CF" tunnel list 2>/dev/null | awk -v n="$TUNNEL_NAME" '$2==n {print $1}')
[ -n "$TUNNEL_ID" ] || { say "could not read the tunnel id"; exit 1; }

# A separate file on purpose: ~/.cloudflared/config.yml often belongs to another
# tunnel on the same box, and overwriting it breaks that tunnel's routes.
CFG="$HOME/.cloudflared/rooted-apologetics.yml"
if [ -f "$HOME/.cloudflared/config.yml" ] && ! grep -q "^tunnel: $TUNNEL_NAME$" "$HOME/.cloudflared/config.yml"; then
  say "leaving ~/.cloudflared/config.yml alone (it belongs to another tunnel)"
fi
sed "s|/home/USER/.cloudflared/TUNNEL-ID.json|$HOME/.cloudflared/$TUNNEL_ID.json|; s|^tunnel: .*|tunnel: $TUNNEL_NAME|" \
  "$REPO_DIR/scripts/tunnel/config.yml" >"$CFG"
say "tunnel config written to $CFG"

say "adding the wildcard DNS record for *.rootedapp.space"
route_out=$("$CF" tunnel route dns --overwrite-dns "$TUNNEL_NAME" "*.rootedapp.space" 2>&1 || true)
printf '%s\n' "$route_out" | sed 's/^/  /'

# `tunnel route dns` uses the zone from the login certificate. If the account has more
# than one zone, the record can land in the wrong one (for example
# *.rootedapp.space.mattjhagen.xyz), and then none of the subdomains resolve.
if ! printf '%s\n' "$route_out" | grep -q 'Added CNAME \*\.rootedapp\.space which'; then
  say ""
  say "WARNING: the DNS record did not land on *.rootedapp.space. The login certificate"
  say "belongs to another zone. Add the record by hand, or log in again for rootedapp.space:"
  say "  dashboard: zone rootedapp.space > DNS > add record"
  say "             CNAME  *  ->  $TUNNEL_ID.cfargotunnel.com  (proxied)"
  say "  or:        $CF tunnel login      # choose rootedapp.space"
  say "             $CF tunnel route dns --overwrite-dns $TUNNEL_NAME '*.rootedapp.space'"
  say "  and delete the record created in the wrong zone."
fi

say "tunnel $TUNNEL_NAME ($TUNNEL_ID) is starting."
say ""
say "To keep it running after logout and reboot, install a separate unit"
say "(do not reuse a cloudflared service that already serves another tunnel):"
say "  sudo mkdir -p /etc/cloudflared"
say "  sudo cp $HOME/.cloudflared/$TUNNEL_ID.json $CFG /etc/cloudflared/"
say "  sudo cp $REPO_DIR/scripts/tunnel/cloudflared-rooted.service /etc/systemd/system/"
say "  sudo chown -R root:root /etc/cloudflared && sudo chmod 600 /etc/cloudflared/*.json"
say "  sudo systemctl daemon-reload && sudo systemctl enable --now cloudflared-rooted"
say "  sudo loginctl enable-linger $USER"
exec "$CF" tunnel --no-autoupdate --config "$CFG" run "$TUNNEL_NAME"
