# Fix prompt for Freebuff on the R510

Paste everything below the line into Freebuff on the R510 (`matt@100.66.125.34`).

---

You are on the R510 as `matt`. Finish the public subdomains for the Apologetics site.
Work in order, fix problems you hit, and give the evidence asked for in step 10.

Known state before you start:

- Tunnel name `rooted-apologetics`, id `bbd870cf-526c-4787-a4ca-65e5d3988c82`.
- Origin server: `~/rooted-apologetics`, `scripts/serve_sections.py` on port 8080, systemd user unit
  `rooted-sections.service`.
- The earlier `cloudflared tunnel route dns` created the record in the wrong zone:
  `*.rootedapp.space.mattjhagen.xyz`, because the login certificate belongs to `mattjhagen.xyz`.
- Public state now: `rootedapp.space` 200, `llt.rootedapp.space` 200, `lds.rootedapp.space` 502,
  and `catholic`, `judaism`, `islam`, `bahai`, `apologetics` have no DNS record at all.

1. Show the current state before changing it:
   `cloudflared tunnel list`, `cloudflared tunnel info rooted-apologetics`,
   `ls -la ~/.cloudflared`, `cat ~/.cloudflared/config.yml`,
   `systemctl --user status rooted-sections --no-pager | head -5`,
   `pgrep -af cloudflared`.
   Do not print the contents of any `*.json` credential file.

2. Try the wildcard with the existing certificate:
   `cloudflared tunnel route dns --overwrite-dns rooted-apologetics '*.rootedapp.space'`
   Then `getent hosts catholic.rootedapp.space`.
   If it resolves, go to step 5.

3. If it fails, or the log says it added `*.rootedapp.space.mattjhagen.xyz` again, the certificate
   is for the wrong zone. Run `cloudflared tunnel login` and look at the zone list it offers. If
   `rootedapp.space` is in the list, choose it — this is the one click that only the account owner
   can make, and it takes a browser on your own machine. Then repeat step 2.
   If `rootedapp.space` is not in the list, stop and say so; the zone is in another account.

4. If the login is not possible right now, stop and report that this is the single open step.

5. Repoint `lds`. Its own record wins over the wildcard and currently answers 502. In the Cloudflare
   dashboard for zone `rootedapp.space`, change the `lds` record to a proxied CNAME with target
   `bbd870cf-526c-4787-a4ca-65e5d3988c82.cfargotunnel.com`, or delete the `lds` record so the
   wildcard covers it.
   Also delete the stray `*.rootedapp.space` record inside zone `mattjhagen.xyz` if it is still there.

6. Make both pieces survive logout and reboot:
   ```
   sudo mkdir -p /etc/cloudflared
   sudo cp ~/.cloudflared/bbd870cf-*.json ~/.cloudflared/config.yml /etc/cloudflared/
   sudo chown -R root:root /etc/cloudflared && sudo chmod 600 /etc/cloudflared/*.json
   sudo cloudflared service install
   sudo systemctl enable --now cloudflared
   sudo loginctl enable-linger matt
   systemctl --user enable rooted-sections.service
   ```
   Check `/etc/cloudflared/config.yml`: the first ingress rule must be hostname `*.rootedapp.space`
   with service `http://127.0.0.1:8080`, and the last rule must be `http_status: 404`.

7. Verify from the box:
   ```
   for h in catholic judaism islam lds bahai apologetics; do
     curl -sS -m 20 -o /tmp/$h.html -w "$h %{http_code} " "https://$h.rootedapp.space/"
     grep -o '<title>[^<]*' /tmp/$h.html | head -1
   done
   ```
   Every line must show `200` and that section's title (for example
   `Catholic Rooted — One Church, Two Families`).
   Content check, not a placeholder:
   `curl -s https://catholic.rootedapp.space/ | grep -c 'class="compare"'` and `... | grep -c 'class="note"'`
   must both be greater than zero.
   Cross-link check: `curl -s -o /dev/null -w '%{http_code}\n' https://catholic.rootedapp.space/islam/`
   must be `200`.

8. Prove it does not depend on the shell you are in:
   `sudo systemctl restart cloudflared; sleep 8;`
   then repeat the loop from step 7 and keep both outputs.

9. Confirm the units:
   `systemctl is-enabled cloudflared`, `systemctl is-active cloudflared`,
   `systemctl --user is-enabled rooted-sections`, `systemctl --user is-active rooted-sections`.

10. Report: which zone the wildcard landed in, the six status lines and titles, the two content
    counts, the cross-link status, the same lines after the connector restart, and the four
    `is-enabled`/`is-active` answers. If step 3 needed the click, say which zone you picked.
