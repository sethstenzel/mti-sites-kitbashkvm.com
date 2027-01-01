#!/bin/bash
# Install the systemd unit, nginx site, certificate and log rotation. Safe to run again. Run as root after
# the app is built (see README) and after changing any of these files:
#   sudo bash /var/www/kitbashkvm.com/deploy/server-setup.sh
# DNS for kitbashkvm.com and www must point here before the first certificate can be issued.
set -euo pipefail

HERE="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"
SITE=/etc/nginx/sites-available/kitbashkvm.com
ENABLED=/etc/nginx/sites-enabled/kitbashkvm.com
CERT=/etc/letsencrypt/live/kitbashkvm.com/fullchain.pem

# Install an nginx config, or put the previous state back if nginx rejects it.
install_site() {
    local previous=""
    if [ -f "$SITE" ]; then
        previous="$(mktemp)"
        cp -p "$SITE" "$previous"
    fi
    install -m 644 "$1" "$SITE"
    ln -sfn "$SITE" "$ENABLED"
    if ! nginx -t; then
        if [ -n "$previous" ]; then cp -p "$previous" "$SITE"; else rm -f "$SITE" "$ENABLED"; fi
        echo "nginx rejected $1; the previous setup is back in place." >&2
        exit 1
    fi
    [ -z "$previous" ] || rm -f "$previous"
    systemctl reload nginx
}

install -d -o appsuser -g appsuser /var/www/kitbashkvm.com/logs
install -m 644 "$HERE/logrotate.conf" /etc/logrotate.d/kitbashkvm-site
install -m 644 "$HERE/kitbashkvm-site.service" /etc/systemd/system/kitbashkvm-site.service
systemctl daemon-reload
systemctl enable --quiet kitbashkvm-site
systemctl restart kitbashkvm-site

if [ ! -f "$CERT" ]; then
    install_site "$HERE/nginx-before-cert.conf"
    certbot certonly --webroot -w /var/www/certbot --cert-name kitbashkvm.com \
        -d kitbashkvm.com -d www.kitbashkvm.com --non-interactive --deploy-hook "systemctl reload nginx"
fi
install_site "$HERE/nginx.conf"
echo "Installed."
