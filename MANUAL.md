# Set up without Skydive

Use this path if you prefer Finder, don't have Skydive or can't run a downloaded script. You only need the ChatGPT desktop app with Codex access and an internet connection for the first task. No GitHub account, screen control or developer tools are required.

## Start with Finder

1. [Get ChatGPT for Mac](https://chatgpt.com/download/) and sign in privately. Check the [Mac requirements](https://help.openai.com/en/articles/9275200-downloading-the-chatgpt-macos-app) if needed.
2. [Download the public ZIP](https://github.com/Jaya-Hoyt/mac-codex-starter/archive/refs/heads/main.zip). In Finder, open Downloads and double-click the ZIP if needed. Use the folder from the download you just made.
3. Choose **Job Search** for applications or **My First Codex Project** for a picnic example. Select that whole folder, choose **Edit → Copy**, **Go → Home**, then **Edit → Paste**. If a folder already exists, cancel and check whether you have already done this step. Keep your work separate from Git and Downloads.
4. In the desktop app choose **Codex**, then open the copied folder in Home as a local project. Start a fresh chat there. Give access only to the chosen folder. [Desktop quickstart](https://learn.chatgpt.com/docs/quickstart)
5. Use the matching request in [the project test](README.md#3-prove-it-works-in-codex) and inspect the actual file in Finder. For the job path, read [START HERE.txt](Job%20Search/START%20HERE.txt) when ready. Use the [phone walkthrough](SKYDIVE.md#connect-a-phone) if desired.

## What's inside

Each folder has a short AGENTS.md file that explains how you want Codex to work. Read it before using the folder. It provides guidance and cannot enforce permissions. [How project instructions work](https://learn.chatgpt.com/docs/agent-configuration/agents-md)

The job project also has three local [skills](https://learn.chatgpt.com/docs/build-skills) under `.agents/skills`. They guide searches, résumé edits and application reviews. These are plain text. If they aren't listed, reopen the local project in a fresh chat. You can still ask for the same tasks in words.

| Folder | What goes there |
| --- | --- |
| Source | Copies you explicitly want to use. Save originals separately. |
| Applications | Drafts and a record of role-specific edits. |
| Ready | Approved files you have checked and want to attach yourself. |

Start with fictional data. The practice example never belongs in a real application. Keep all personal work in your private copy. Local project files you use with an AI service may be processed by that service. Private GitHub repositories are online storage. A repository is not needed to use this folder.

If using your phone, open an approved export through your preferred private file transfer method. The paired chat does not guarantee that the file is already on your phone. Verify its name, contents and employer before attaching it. [Built-in browser limits](https://learn.chatgpt.com/docs/browser)

## Optional launcher

[Inspect the script](Start.command) before running it. Double-click **Start.command** in Finder if you prefer a choice of projects in Terminal. Press Return to skip. If blocked, keep your security settings and use Finder. The local setup works offline.

For command-line use, open a fresh Terminal window. Type `cd` and a space, drag the extracted folder from Finder into the window and press Return. Check `pwd` first. Run only the commands you need.

| Command | What it does |
| --- | --- |
| `./Start.command --check` | Reports macOS and checks for the current ChatGPT app in the usual Applications folders. It doesn't check sign-in, entitlement or permissions. |
| `./Start.command --status` | Checks known filenames in Home without displaying personal content. |
| `./Start.command --jobs` | Creates **Job Search** with blank instructions, sample data and local skills. |
| `./Start.command --setup` | Creates **My First Codex Project** with the picnic files. |
| `./Start.command --verify-jobs` | Checks for a nonempty **Practice result.txt** in the default job folder. |
| `./Start.command --verify` | Checks for a nonempty **Checklist.txt** in the default picnic folder. |
| `./Start.command --guide` | Prints the optional control and phone steps. |
| `./Start.command --git` | Checks for Apple Git. |
| `./Start.command --install-git` | Requests Apple's Command Line Tools dialog only if Apple Git is missing. The owner handles approval. |

Result checks only confirm that a nonempty regular file exists. You check the contents. The script copies an explicit list of files and refuses to overwrite edited projects. It does not download code, read your account, enable permissions, modify global Codex settings, start a remote service, upload anything or change power settings.

## Optional keep-awake script

Skip this if your Mac already stays awake for remote sessions. The script asks macOS to keep the whole Mac awake, even with a MacBook lid closed. Neither the launcher nor the guidance updater installs or runs it.

**Only the Mac owner should do this, while at the Mac.** [Review the script](scripts/clamshell-awake.sh) in the extracted starter first. It uses administrator access to change an undocumented, system-wide sleep setting. Use one copy at a time. On AC power there is no time limit. On battery it checks every 30 seconds and tries to restore sleep at 20% or below.

1. End screen assistance. In a new Terminal window, type `cd` followed by a space, drag the extracted starter folder into the window and press Return. Check the folder with `pwd`.
2. Run `sudo /bin/bash ./scripts/clamshell-awake.sh` yourself. Look for “Sleep override enabled” and keep Terminal open. Test the connection from your phone while you are still next to the Mac.
3. When you can safely let the Mac sleep, press **Control-C** in that window. Check `ioreg -r -c IOPMrootDomain | grep SleepDisabled` for `No`. Restoring sleep can disconnect your phone.

A crash or forced quit can leave the override on. If the script has stopped, `SleepDisabled` still reads `Yes` and nothing else needs the override, run `sudo pmset -a disablesleep 0` locally and check again.

## Private repository

Use [GitHub's template feature](https://github.com/Jaya-Hoyt/mac-codex-starter/generate) to make a private copy of the **blank** starter. A fork of the public project would also be public. Verify the username and the Private badge. Do not upload local workspaces or application files.

If you want a local checkout and already have Git and the GitHub CLI, use your own signed-in account. Replace OWNER and REPO with the approved GitHub username and repository name. Stop for any authentication step and complete it privately. Never paste credentials into commands.

```sh
gh api --hostname github.com user --jq .login
gh repo view github.com/OWNER/REPO --json nameWithOwner,visibility,isFork
```

Check the exact owner and name, PRIVATE visibility and isFork set to false. Choose a new location outside the project with no folder of the same name. With permission, clone the verified repository into Home.

```sh
cd "$HOME"
gh repo clone https://github.com/OWNER/REPO
```

If the CLI isn't installed, you can use the online copy directly. A ZIP snapshot doesn't sync. An independent template does not receive changes automatically. Follow [Update my job instructions](GUIDANCE.md) to compare the Mac with your own ZIP or checkout, review an update or undo it. Do not push changes as part of the guided setup.

## Recovery and removal

- **Paused or interrupted?** Reopen the [setup link](https://github.com/Jaya-Hoyt/mac-codex-starter) and say “Continue my setup.” No log is saved. Check your chosen folder, don't redo successful steps, and tell Skydive if you used another name.
- **Can't see the project?** Verify you're on the correct Mac, in the right account and workspace, and using a local project. Avoid granting access to your entire home folder.
- **Wrong or incomplete folder?** Preserve it. Copy the clean example under a new name using Finder and inspect it before moving any work.
- **Want to undo setup?** Save wanted files before moving a practice folder to Trash yourself. Review paired devices under ChatGPT → Settings → Connections. Review screen access under System Settings → Privacy & Security. Don't remove access someone is currently using. Optional Git installations and online repositories are separate.

To test a change, use a Git checkout on macOS with Python 3.9 or newer. Run `python3 -B -m unittest discover -s tests -v`. Tests use temporary homes and stand-ins for the Apple installer. They never pair devices or exercise real accounts.
