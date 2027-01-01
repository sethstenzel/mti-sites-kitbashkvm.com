# kitbashkvm.com

Product website for KitBash KVM products and applications, built with
[Django](https://www.djangoproject.com/) and [Wagtail](https://wagtail.org/).

## Run it locally

Needs [uv](https://docs.astral.sh/uv/).

```bash
uv sync
cp .env.example .env
uv run python manage.py migrate
uv run python manage.py import_content    # starting pages
uv run python manage.py createsuperuser
uv run python manage.py runserver
```

The site is at <http://localhost:8000> and the admin at <http://localhost:8000/admin/>.

Tests: `uv run python manage.py test mti_sites_kitbashkvm_com --parallel`

## Edit pages

Sign in at `/admin/`, then Pages > Home. Each page is a stack of blocks: text, image, buttons,
products and video. BUY in the menu goes to the store address on the Home page. "Show in menus" on a page's Promote tab puts it in the menu.

The design, text and addresses come from the Internet Archive's copies of the original WordPress site.

## Where things live

| Path | What |
| --- | --- |
| `src/mti_sites_kitbashkvm_com/website/` | Models, templates, styles, tests |
| `src/mti_sites_kitbashkvm_com/website/seed/` | Starting pages and images |
| `deploy/` | systemd, nginx, gunicorn and logrotate config |
| `var/` | Database, uploads, backups. **Not in git.** |

## Deploy

Content changes go live from the admin. For code changes, push to `main`, then run
`gh workflow run ci.yml`. That runs the tests and moves `release` up to `main`. Then, on the server:

```bash
sudo -u appsuser bash /var/www/kitbashkvm.com/deploy.sh update
```

It backs up the database, installs, migrates, reloads gunicorn and checks the site's health. If anything
fails it goes back to the previous commit.

### First install

Point DNS for `kitbashkvm.com` and `www` at the server, then as `appsuser`:

```bash
git clone -b release https://github.com/sethstenzel/mti-sites-kitbashkvm.com.git /var/www/kitbashkvm.com
cd /var/www/kitbashkvm.com
# create .env containing DJANGO_SECRET_KEY, mode 600
uv sync --frozen --no-dev
.venv/bin/python manage.py migrate
.venv/bin/python manage.py import_content
.venv/bin/python manage.py collectstatic --noinput
git rev-parse HEAD > var/release
```

Then, as root, `bash deploy/server-setup.sh` installs the service, nginx site and certificate.
