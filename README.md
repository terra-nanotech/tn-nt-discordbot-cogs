# Terra Nanotech Discordbot Cogs<a name="terra-nanotech-discordbot-cogs"></a>

[![Version](https://img.shields.io/pypi/v/tnnt-discordbot-cogs?label=release)](https://pypi.org/project/tnnt-discordbot-cogs/)
[![License](https://img.shields.io/badge/license-GPLv3-green)](https://github.com/terra-nanotech/tn-nt-discordbot-cogs/blob/master/LICENSE)
[![Python](https://img.shields.io/pypi/pyversions/tnnt-discordbot-cogs)](https://pypi.org/project/tnnt-discordbot-cogs/)
[![Django](https://img.shields.io/pypi/djversions/tnnt-discordbot-cogs?label=django)](https://pypi.org/project/tnnt-discordbot-cogs/)
![pre-commit](https://img.shields.io/badge/pre--commit-enabled-brightgreen?logo=pre-commit&logoColor=white)
[![pre-commit.ci status](https://results.pre-commit.ci/badge/github/terra-nanotech/tn-nt-discordbot-cogs/master.svg)](https://results.pre-commit.ci/latest/github/terra-nanotech/tn-nt-discordbot-cogs/master)
[![Code Style: black](https://img.shields.io/badge/code%20style-black-000000.svg)](http://black.readthedocs.io/en/latest/)
[![Checks](https://github.com/terra-nanotech/tn-nt-discordbot-cogs/actions/workflows/automated-checks.yml/badge.svg)](https://github.com/terra-nanotech/tn-nt-discordbot-cogs/actions/workflows/automated-checks.yml)
[![codecov](https://codecov.io/gh/terra-nanotech/tn-nt-discordbot-cogs/branch/master/graph/badge.svg?token=G1VYTF5YEQ)](https://codecov.io/gh/terra-nanotech/tn-nt-discordbot-cogs)
[![Translation status](https://weblate.ppfeufer.de/widget/alliance-auth-apps/terra-nanotech-discordbot-cogs/svg-badge.svg)](https://weblate.ppfeufer.de/engage/alliance-auth-apps/)
[![Contributor Covenant](https://img.shields.io/badge/Contributor%20Covenant-2.1-4baaaa.svg)](https://github.com/terra-nanotech/tn-nt-discordbot-cogs/blob/master/CODE_OF_CONDUCT.md)
[![Alliance Auth Compatibility](https://img.shields.io/badge/Alliance_Auth-v5-brightgreen)](https://gitlab.com/allianceauth/allianceauth)

A collection of cogs for
[AA-Discordbot](https://github.com/pvyParts/allianceauth-discordbot)

______________________________________________________________________

<!-- mdformat-toc start --slug=github --maxlevel=6 --minlevel=2 -->

- [Important Information](#important-information)
- [Requirements](#requirements)
- [Installation](#installation)
- [Commands](#commands)
- [Changelog](#changelog)
  - [3.6.0 - 2026-12-07](#360---2026-12-07)
    - [Changed](#changed)
    - [Removed](#removed)
- [Translation Status](#translation-status)

<!-- mdformat-toc end -->

______________________________________________________________________

## Important Information<a name="important-information"></a>

These Discord bot COGs are specially tailored for the corporation Terra Nanotech.
They are COGs of apps we use, so they fit our needs.

> [!NOTE]
>
> If you install this app, you need to be aware that there will be
> no support for any kind of issues you might encounter, and you have to figure it out
> on your own.

<!-- requirements:generated:start -->

## Requirements<a name="requirements"></a>

> [!NOTE]
>
> All requirements except Python are installed or updated automatically if needed.
>
> If the required Alliance Auth version is higher than your installed version, update Alliance Auth manually first to prevent issues.

| Requirement                                                            | Version constraint |
| ---------------------------------------------------------------------- | ------------------ |
| Python                                                                 | `>=3.12,<3.15`     |
| [Alliance Auth](https://pypi.org/project/allianceauth/)                | `>=5.5,<6`         |
| [AA-Discordbot](https://pypi.org/project/allianceauth-discordbot/)     | `>=5`              |
| [Django EVEOnline SDE](https://pypi.org/project/django-eveonline-sde/) | `>=2`              |

<!-- requirements:generated:end -->

## Installation<a name="installation"></a>

```shell
pip install tnnt-discordbot-cogs==3.5.0
```

In `local.py`:

```python
INSTALLED_APPS += [
    # ...
    "eve_sde",  # Only if not already added for another app
    "tnnt_discordbot_cogs",
    # ...
]

# This line right below the `INSTALLED_APPS` list, and only if not already added for another app
INSTALLED_APPS = ["modeltranslation"] + INSTALLED_APPS

# Add the following scheduled task, if not already added for another app
# https://github.com/Solar-Helix-Independent-Transport/django-eveonline-sde
if "eve_sde" in INSTALLED_APPS:
    # Run 30 minutes past the hour UTC
    CELERYBEAT_SCHEDULE["EVE SDE :: Check for SDE Updates"] = {
        "task": "eve_sde.tasks.check_for_sde_updates",
        "schedule": crontab(minute="30"),
        "apply_offset": True,
    }

    # Set the following when you have a bare metal installation, or Docker with a
    # non-standard storage for `myauth`
    ESDE_TASK_SPLIT = True
```

Run DB migrations and restart supervisor.
Now, run the `esde_load_sde` command to populate the database with the SDE data:

```shell
python manage.py esde_load_sde
```

## Commands<a name="commands"></a>

| Module/Cog                              | Group    | Command             | Description                                                                                                |
| --------------------------------------- | -------- | ------------------- | ---------------------------------------------------------------------------------------------------------- |
| `tnnt_discordbot_cogs.cogs.about`       |          | `about`             | Shows information about the bot                                                                            |
| `tnnt_discordbot_cogs.cogs.admin`       | `admin`  | `add_role`          | Add a role as read/write to a channel                                                                      |
|                                         | `admin`  | `add_role_read`     | Add a role as read only to a channel                                                                       |
|                                         | `admin`  | `clear_empty_roles` | Deletes all roles in the server that have no members                                                       |
|                                         | `admin`  | `commands`          | Returns a list of all slash commands available to the bot                                                  |
|                                         | `admin`  | `demote_from_god`   | Demote yourself from being a god                                                                           |
|                                         | `admin`  | `demote_all_gods `  | Demote all current gods                                                                                    |
|                                         | `admin`  | `empty_roles`       | Returns a list of all roles in the server, including those with no members and those without an auth group |
|                                         | `admin`  | `force_sync`        | Queue update tasks for a character and all their alts                                                      |
|                                         | `admin`  | `get_webhooks`      | Returns a list of all webhooks in the channel                                                              |
|                                         | `admin`  | `new_channel`       | Create a new channel in the specified category and set permissions for the first role                      |
|                                         | `admin`  | `orphans`           | Returns a list of all users in the server that do not have a corresponding DiscordUser in Auth             |
|                                         | `admin`  | `promote_to_god`    | Promote yourself to god                                                                                    |
|                                         | `admin`  | `rem_role`          | Remove a role from a channel                                                                               |
|                                         | `admin`  | `stats`             | Returns the bot's task statistics, including uptime, task stats, rate limits, and pending tasks            |
|                                         | `admin`  | `sync_commands`     | Sync the bot's commands with Discord                                                                       |
|                                         | `admin`  | `uptime`            | Returns the uptime of the bot                                                                              |
|                                         | `admin`  | `versions`          | Returns a list of all AA apps and their versions                                                           |
| `tnnt_discordbot_cogs.cogs.auth`        |          | `auth`              | Returns a link to the TN-NT Auth System                                                                    |
| `tnnt_discordbot_cogs.cogs.locate`      |          | `locate`            | Locate a character and all its alts                                                                        |
| `tnnt_discordbot_cogs.cogs.lookup`      | `lookup` | `character`         | Looks up a character in the Auth system and returns information about them                                 |
|                                         | `lookup` | `corporation`       | Looks up a corporation and returns information about its members                                           |
| `tnnt_discordbot_cogs.cogs.models`      | `models` | `populate`          | Populate Django Models for all channels in the server                                                      |
| `tnnt_discordbot_cogs.cogs.price_check` | `price`  | `all_markets`       | Check an item price on all major market hubs                                                               |
|                                         | `price`  | `amarr`             | Check an item price on Amarr market                                                                        |
|                                         | `price`  | `dodixie`           | Check an item price on Dodixie market                                                                      |
|                                         | `price`  | `hek`               | Check an item price on Hek market                                                                          |
|                                         | `price`  | `jita`              | Check an item price on Jita market                                                                         |
|                                         | `price`  | `plex`              | Check the PLEX price on the global PLEX market                                                             |
|                                         | `price`  | `rens`              | Check an item price on Rens market                                                                         |
| `tnnt_discordbot_cogs.cogs.recruit_me`  |          | `recruit_me`        | Get hold of a recruiter                                                                                    |
| `tnnt_discordbot_cogs.cogs.routes`      |          | `route`             | Find a route in EVE (with Jumpbridges)                                                                     |
|                                         |          | `jumpbridges`       | List all known Jumpbridges                                                                                 |
| `tnnt_discordbot_cogs.cogs.where_is`    |          | `where_is`          | Find where you missplaced your stuff                                                                       |

<!-- changelog:generated:start -->

## Changelog<a name="changelog"></a>

### [3.6.0](https://github.com/terra-nanotech/tn-nt-discordbot-cogs/compare/v3.5.0...v3.6.0) - 2026-12-07<a name="360---2026-12-07"></a>

#### Changed<a name="changed"></a>

- Bump `django-eveonline-sde` dependency to >=2.0.0

#### Removed<a name="removed"></a>

- Support for Python 3.11

See the [full changelog](https://github.com/terra-nanotech/tn-nt-discordbot-cogs/blob/master/CHANGELOG.md).

<!-- changelog:generated:end -->

## Translation Status<a name="translation-status"></a>

[![Translation status](https://weblate.ppfeufer.de/widget/alliance-auth-apps/terra-nanotech-discordbot-cogs/matrix-auto.svg)](https://weblate.ppfeufer.de/engage/alliance-auth-apps/)

Do you want to help translate this app into your language or improve the existing
translation? - [Join our team of translators][weblate engage]!

<!-- Inline Links -->

[weblate engage]: https://weblate.ppfeufer.de/engage/alliance-auth-apps/ "Weblate Translations"
