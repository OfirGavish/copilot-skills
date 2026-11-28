# Ofir's Copilot skills

Seven installable skills by [Ofir Gavish](https://github.com/OfirGavish). Download **one skill ZIP** from the catalog, not GitHub's **Code > Download ZIP**, which contains the whole repository. For local, folder-based installation, copy the complete skill folder, not just its `SKILL.md`.

## Choose a skill for your platform

The **Platform / agent** column lists intended hosts, not a guarantee of tool access. For example, an agent that can read instructions but can't edit a presentation can provide a transition plan, not an edited deck.

| Skill | Platform / agent | What it does | Download |
|---|---|---|---|
| [PowerPoint Transitions](.github/skills/powerpoint-transitions) | Microsoft 365 Copilot Chat, Cowork, Autopilot, Scout, Copilot Studio (Microsoft Copilot harness), and GitHub Copilot in VS Code; Microsoft Copilot Code via an explicit local-folder workflow. [Host guide](.github/skills/powerpoint-transitions/references/hosts.md) | Choose classic transitions, automatically matched objects, or both. | [ZIP](https://github.com/OfirGavish/copilot-skills/raw/refs/heads/main/packages/powerpoint-transitions.zip) |
| [NOVA Deck Designer — PowerPoint edition](.github/skills/nova-deck-designer) | **Copilot in PowerPoint** | Build an editable deck from four English/Hebrew, dark/light templates. | [ZIP](https://github.com/OfirGavish/copilot-skills/raw/refs/heads/main/packages/nova-deck-designer.zip) · [Install in PowerPoint](#install-nova-in-powerpoint) |
| [NOVA portable edition — Bilingual Multi-Template Deck Builder](.github/skills/bilingual-multi-template-deck-builder) | **Copilot Cowork, Copilot Studio (Microsoft Copilot harness), or Microsoft Scout** | Build from the same four templates outside PowerPoint. Requires native template-editing tools or Python, plus file output. | [ZIP](https://github.com/OfirGavish/copilot-skills/raw/refs/heads/main/packages/bilingual-multi-template-deck-builder.zip) · [Install by host](#install-nova-in-cowork-copilot-studio-or-scout) |
| [Hebrew-English Bidi](.github/skills/hebrew-english-bidi) | **Cowork and Copilot Studio** (tested in the [CAT submission](https://github.com/microsoft/cat-agent-skills/pull/388)). Scout was not validated there. The [install guide](https://github.com/OfirGavish/hebrew-english-bidi-skill#install) also covers Copilot in PowerPoint and GitHub Copilot in VS Code. | Fix mixed right-to-left and left-to-right text without reversing or translating it. | [ZIP](https://github.com/OfirGavish/copilot-skills/raw/refs/heads/main/packages/hebrew-english-bidi.zip) |
| [Copilot Chat Recovery](.github/skills/copilot-chat-recovery) | Microsoft 365 Copilot Chat or an agent built with Agent Builder | Guides a manual Purview export, then reconstructs a transcript from the uploaded ZIP. Does not restore the chat UI. | [ZIP](https://github.com/OfirGavish/copilot-skills/raw/refs/heads/main/packages/copilot-chat-recovery-skill.zip) |
| [Cowork / Scout Chat Recovery](.github/skills/cowork-copilot-chat-recovery) | Cowork or Microsoft Scout | Uses authorized browser tools to assist with the Purview export, or accepts an existing export for offline reconstruction. | [ZIP](https://github.com/OfirGavish/copilot-skills/raw/refs/heads/main/packages/cowork-copilot-chat-recovery-skill.zip) |
| [Calendar Sync Automation](.github/skills/calendar-sync-automation) | Clawpilot with authorized browser, WorkIQ calendar tools, and scheduling | Sync Google Calendar and Outlook using ICS. Installing the skill doesn't grant calendar access. | [ZIP](https://github.com/OfirGavish/copilot-skills/raw/refs/heads/main/packages/calendar-sync-automation.zip) |

## Install NOVA in PowerPoint

1. Download the [PowerPoint edition ZIP](https://github.com/OfirGavish/copilot-skills/raw/refs/heads/main/packages/nova-deck-designer.zip) and extract it. Use the `nova-deck-designer` folder that **directly contains `SKILL.md`**, along with `assets`, `references`, and `scripts`.
2. In the **Copilot pane in PowerPoint**, open **Settings (…) > Manage skills > Custom skills**. Select **Create OneDrive folder** if needed, then **Open skills folder**.
3. Copy the complete `nova-deck-designer` folder into that OneDrive folder. Wait for sync, select **Refresh** in **Manage skills**, and start a **new chat**.
4. Try: **“Use NOVA Deck Designer to create a new English, dark-theme presentation from these project notes.”** Supply the notes and check that Copilot returns an editable PowerPoint file. If **Custom skills** is unavailable, see the [PowerPoint installation guide](https://github.com/OfirGavish/copilot-powerpoint-template-skill/blob/main/docs/INSTALLATION.md).

## Install NOVA in Cowork, Copilot Studio, or Scout

Download the [portable edition ZIP](https://github.com/OfirGavish/copilot-skills/raw/refs/heads/main/packages/bilingual-multi-template-deck-builder.zip). Its skill name is `bilingual-multi-template-deck-builder`. Use **this ZIP**, not the PowerPoint edition; it has `SKILL.md` at the archive root.

| Host | Install and verify |
|---|---|
| **Copilot Cowork** | In **Plugins** (or **Customize**), choose **Add > Upload** and select the whole ZIP. Start a fresh task and select the installed skill. |
| **Copilot Studio** | Open an agent built with the **Microsoft Copilot harness**. Go to **Build > Skills > Add skill > Upload a skill** and select the whole ZIP. Start a new **Preview** chat and verify that it returns a downloadable presentation before publishing. |
| **Microsoft Scout** | For local folder installation, extract the ZIP contents into `~/.copilot/skills/bilingual-multi-template-deck-builder/`. Confirm `SKILL.md` is directly inside that folder next to `assets`, `references`, and `scripts`. Start a new session and check that Scout discovers the skill. |

Try: **“Use Bilingual Multi-Template Deck Builder to create a new Hebrew, light-theme deck from these notes. Return the editable PowerPoint file.”** All four templates are included; do not install just the Markdown file. See the [portable guide](.github/skills/bilingual-multi-template-deck-builder/README.md#install-the-complete-package) for runtime requirements and troubleshooting.

## Start with PowerPoint Transitions

1. Download its ZIP above and use your host's skill upload, or copy its folder into `~/.copilot/skills/` for personal use in a supporting local host.
2. Attach a presentation and ask: **"Make the transitions in this deck follow the story."** Choose *Classic transitions only*, *Matched objects only*, or *Both*.
3. For an example with no guessing: **"Use matched objects only. Follow the product photo and its caption into the detail slide; leave other slide transitions alone."**

The [host guide](.github/skills/powerpoint-transitions/references/hosts.md) covers Copilot Chat, Cowork, Copilot Code, Autopilot, Scout, Copilot Studio's Microsoft Copilot harness, and GitHub Copilot. File editing requires an appropriate runtime; otherwise the skill returns a plan.

## What goes in a skill?

`SKILL.md` is the required entry point. Add `references/` for supporting documentation, `scripts/` for executable helpers, and `assets/` only for files the skill needs at runtime. PowerPoint Transitions includes a Python editor and a host reference but needs no assets. The NOVA builders, by contrast, ship actual `.pptx` templates in `assets/templates/`. Development tests live in source, not the installable ZIPs.

The NOVA Deck Designer and Hebrew-English Bidi ZIPs retain their original enclosing-folder layout. The other five have `SKILL.md` at the ZIP root. Use the complete folder if your host expects folder installation. For a host explicitly requiring a root manifest, rezip the **contents** of the enclosing folder, including its notices.

## Source snapshots and notices

The imports below are copies, not redirects or live mirrors. Their original repositories retain commit history, releases, issues, and license details.

| Imported from | What was brought over |
|---|---|
| [copilot-powerpoint-template-skill @ 6c458d8](https://github.com/OfirGavish/copilot-powerpoint-template-skill/tree/6c458d8e0b124e64943be5bfe8eaa116b86d255f) | NOVA skill folder and the upstream-assembled portable edition, including the shared renderer and all four templates. Both are the original custom-license editions, **not** the separate CAT MIT edition. |
| [hebrew-english-bidi-skill @ a7ecda6](https://github.com/OfirGavish/hebrew-english-bidi-skill/tree/a7ecda6c166fa03534237b23a114df8a4d4f4001) | Skill manifest, format-specific references and MIT license. |
| [copilot-chat-recovery-skills @ c338347](https://github.com/OfirGavish/copilot-chat-recovery-skills/tree/c33834766aa6b164aded43324f4a23f60c7fc0dc) | Both runtime folders, including bundled scripts, installation instructions and third-party notices. Source folders here use their manifest names; ZIPs retain their upstream filenames. |
| [calendar-sync-automation-skill @ ea5ca4b](https://github.com/OfirGavish/calendar-sync-automation-skill/tree/ea5ca4b53c255e9821b376ead682d4da5827d796) | Original Clawpilot instructions given a standard `SKILL.md` name and discovery frontmatter, plus the original MIT license. |

## Maintain the collection

Edit or add a skill under `.github/skills/<name>/`. Stage its intended runtime files, run `python tools/package_skills.py`, and commit the source with its updated ZIP. The packager reads tracked paths (excluding skill tests), so temporary untracked files aren't distributed. Use the upstream sources above when refreshing an imported skill.
