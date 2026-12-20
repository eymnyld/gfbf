# gfbf

[Türkçe / Turkish](README.md) · English

gfbf is a daily WhatsApp message scheduler for Python 3.11 and later. The sample
config sends a template message every day at 10:00 in the Istanbul time zone.

[Setup guide and demo](https://gfbf.vercel.app/en/) · [PyPI](https://pypi.org/project/gfbf/)

## Install

```sh
pip3 install gfbf
```

For the ice cream greeting, unzip the [installer archive](https://gfbf.vercel.app/assets/gfbf-kurucu.zip),
open the extracted `gfbf` folder, and run:

```sh
python3 install.py
```

On Windows, run `py install.py`. The installer creates a local `.venv` and
prints `just offer ice cream` after installation succeeds.

## Configure WhatsApp

In your Meta developer dashboard, open WhatsApp API Setup and get a WhatsApp
Business sender number, its phone number ID, and an access token with messaging
permissions. [Meta setup guide](https://developers.facebook.com/documentation/business-messaging/whatsapp/overview/)

[Download the sample config](https://gfbf.vercel.app/assets/gfbf.en.toml) and save
it as `gfbf.toml` in your working folder. Replace the example phone number ID
and recipient number. Use the Graph API version configured for your app.

For a first test, use Meta’s `hello_world` template with a recipient registered
in the test panel. For your own message, set the name and language of a template
approved in WhatsApp Manager. If it has numbered text placeholders such as
`{{1}}`, add `body_parameters = ["Alex"]`. For more daily messages, add a
`[[jobs]]` section with a unique `id` for each one.
[Meta’s template example](https://www.postman.com/meta/whatsapp-business-platform/request/o65u5m5/send-message-template-text)

## Run the scheduler

Set `GFBF_WHATSAPP_TOKEN` in your current shell. If you used `install.py`, activate
the virtual environment first with `source .venv/bin/activate` on macOS or
`.venv\Scripts\Activate.ps1` in Windows PowerShell.

macOS (zsh)

```zsh
read -rs 'GFBF_WHATSAPP_TOKEN?Meta access token: '
export GFBF_WHATSAPP_TOKEN
gfbf run gfbf.toml
```

Windows (PowerShell)

```powershell
$env:GFBF_WHATSAPP_TOKEN = (Get-Credential -UserName "Meta" -Message "Enter the token in the password field").GetNetworkCredential().Password
gfbf run gfbf.toml
```

Keep the terminal open. If the scheduler starts after 10:00, it attempts that
day’s message immediately and skips prior days. It records one attempt per job
per day in `gfbf.sqlite3` next to the config file. It leaves failed or
inconclusive attempts for that day without automatically retrying them. The log
shows when Meta accepts a request. Press Ctrl+C to stop the scheduler.

## Use it from Python

```python
import os

from gfbf import DailyJob, Scheduler, WhatsApp

client = WhatsApp(
    phone_number_id="123456789012345",
    token=os.environ["GFBF_WHATSAPP_TOKEN"],
    api_version="v27.0",
)
job = DailyJob(
    id="morning",
    at="10:00",
    timezone="Europe/Istanbul",
    to="+905551234567",
    template="hello_world",
    language="en_US",
)
Scheduler(client, [job], state="gfbf.sqlite3").run_forever()
```

If you have your own event loop, call `run_pending()` to check for due jobs
once. Call `client.send_template(to, template, language)` to send a template
right away.

## Publish a release to PyPI

This repository uses [PyPI Trusted Publishing](https://docs.pypi.org/trusted-publishers/).
For a new repository, set the project and repository name to `gfbf`, the
workflow file to `publish.yml`, and the environment to `pypi`. Enter the
repository owner’s GitHub username or organization name.

In GitHub Actions, open **Build and publish to PyPI**, select **Run workflow**,
and choose the `main` branch. The job builds and uploads both the wheel and
source distribution. Regular pushes and pull requests build and validate the
package. Increase the version in `pyproject.toml` before a new release.

## 🍨 The back table

**G**ood morning at 10:00.\
**F**resh pistachio for BF.\
**B**ring a strawberry cone for GF.\
**F**or the bill, ask PyPI.

<details>
<summary>💌 A note from GF to BF</summary>

10:00 is the reminder. Make the hour and minutes match in the [demo](https://gfbf.vercel.app/en/#demo) and watch what happens.

</details>

<details>
<summary>🧾 Receipt from the ice cream shop</summary>

```text
1 × strawberry cone   GF
1 × pistachio cone    BF
1 × four letters      PyPI
--------------------------
TOTAL                 gfbf
```

<details>
<summary>Turn over the receipt 🍒</summary>

> Relationship status: `paired`.\
> Cone sharing: `permission denied`.

Rumor has it the password is the four-letter word you type after `pip install`.

</details>
</details>

<details>
<summary>🕹️ A key sequence from the junk drawer</summary>

`↑ ↑ ↓ ↓ ← → ← → B A`\
On a touchscreen, whisper `konami` at the [back door](https://gfbf.vercel.app/en/).

</details>

<!--
GF: Is the name still available?
BF: It was.
Today's special: just offer ice cream.
P.S. Something happens when you pick both cones.
-->
