# Prompt for the Freebuff CLI on the R510

Copy everything below the line into Freebuff on the R510 (`matt@100.66.125.34`).

---

You are on the R510 server (host `r510`, user `matt`). Objective: serve the Rooted Apologetics
library on six public subdomains through a Cloudflare Tunnel, and leave it running after a reboot.

Repository: `https://github.com/Mattjhagen/Living-Legacy-Translation`, branch `main`, public.
The site is plain static HTML. `scripts/serve_sections.py` routes by hostname, and
`scripts/tunnel/` holds the tunnel config, setup script and installer.

1. Check the box has `git`, `python3`, `curl`, `curl`, and `systemd` (`systemctl --version`).
   Install any missing package with `sudo apt-get install -y <pkg>`.
2. Run the installer:
   `curl -fsSL https://raw.githubusercontent.com/Mattjhagen/Living-Legacy-Translation/main/scripts/tunnel/install-r510.sh | sh`
   It installs `cloudflared` to `~/.local/bin`, clones the site to `~/rooted-apologetics`,
   starts the hostname router on port 8080, and installs the systemd user service
   `rooted-sections.service`.
3. The installer stops and asks for Cloudflare authorisation. Run
   `~/.local/bin/cloudflared tunnel login`, show the printed URL to the user, and wait until they
   approve the `rootedapp.space` zone. If they already have a tunnel token, skip the login and run
   `CLOUDFLARE_TUNNEL_TOKEN=<token> sh ~/rooted-apologetics/scripts/tunnel/install-r510.sh`
   (keep the token out of shell history and out of the repository).
4. Run the installer again. It creates the tunnel `rooted-apologetics`, adds the proxied CNAME
   `*.rootedapp.space` -> `<tunnel-id>.cfargotunnel.com`, and starts the tunnel.
5. Make the tunnel survive a reboot, with root ownership of the config:
   `sudo mkdir -p /etc/cloudflared`
   `sudo cp ~/.cloudflared/<tunnel-id>.json ~/.cloudflared/config.yml /etc/cloudflared/`
   `sudo chown -R root:root /etc/cloudflared && sudo chmod 600 /etc/cloudflared/*.json`
   `sudo cloudflared service install`
   `sudo systemctl enable --now cloudflared`
   Also enable the site server for boot: `sudo loginctl enable-linger matt`
6. Verify locally (all must return 200):
   `for h in catholic judaism islam bahai apologetics lds; do curl -s -o /dev/null -w "$h %{http_code}\n" -H "Host: $h.rootedapp.space" http://127.0.0.1:8080/; done`
   Then check the cross-link and a bad host:
   `curl -s -o /dev/null -w '%{http_code}\n' -H 'Host: catholic.rootedapp.space' http://127.0.0.1:8080/islam/` must be 200.
   `curl -s -o /dev/null -w '%{http_code}\n' -H 'Host: bogus.rootedapp.space' http://127.0.0.1:8080/` must be 404.
7. Verify publicly, from the box:
   `for h in catholic judaism islam bahai apologetics lds; do curl -s -o /dev/null -w "$h %{http_code}\n" https://$h.rootedapp.space/; done`
   If a name does not resolve, the wildcard record is missing. Add it in Cloudflare DNS as a proxied
   CNAME `*` -> `<tunnel-id>.cfargotunnel.com`, or run
   `~/.local/bin/cloudflared tunnel route dns rooted-apologetics '*.rootedapp.space'`.
   Do not change the records for `llt` or the apex `rootedapp.space`.
8. Do not edit site content. If a script bug blocks you, fix it in `scripts/` and say what you changed.
   Never commit a certificate, a tunnel token or any credential.
9. To update the site later: `git -C ~/rooted-apologetics pull --ff-only`; the server serves files from
   disk, so no restart is needed.

Report back: the tunnel id, `systemctl status cloudflared` state, `systemctl --user status
rooted-sections` state, the HTTP status for all six hosts locally and publicly, and the tunnel log
lines that show four connections registered.
