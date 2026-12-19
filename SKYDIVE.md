# Set up your Mac with Skydive

**You drive.** Choose which parts to set up. Skydive can explain the next click, operate an app or run the starter in Terminal while you watch. Stay at the Mac throughout. No GitHub account is required to practice.

## Before sharing your screen

1. Install or update the [ChatGPT desktop app](https://chatgpt.com/download/) and sign in yourself. [Download this starter](https://github.com/Jaya-Hoyt/mac-codex-starter/archive/refs/heads/main.zip) and expand the ZIP in Finder. Keep the folder open.
2. Close or hide anything private, including other Terminal sessions. Look for **Skydive** beside your profile. It requires macOS 26 or newer and an eligible account. If unavailable, open **Start Here.pdf** in the download and use the Finder steps.
3. Review screen recording and control requests yourself. Type the prompt below to start. Voice mode uses your microphone and can act while you speak. Select **Stop** or press **Esc twice within one second** to stop an action. End voice listening with the waveform. [Skydive controls](https://learn.chatgpt.com/docs/features/skydive)

## Give Skydive this prompt

> Help me set up this Mac one step at a time. Use the Mac starter folder I opened in Finder. Explain each command in plain language first. Open a new Terminal window, check that you're in the starter folder, and run ./Start.command --check. Ask before copying the sample project. Help me try the picnic exercise in Codex and check the result in Finder. Then offer Git, a private GitHub copy, Calculator control and phone access as separate choices. Follow SKYDIVE.md for the steps I pick. Stop and let me take over before sign-up, sign-in, verification, permissions, pairing or any private prompt. Never view or enter credentials. Ask before installing software or creating anything online. Keep my personal files out of Git. Never push, publish or change account, network, sleep or security settings.

## Walkthrough for the assistant and the person at the Mac

Use only the steps the person selects. If the download doesn't match this guide, a command fails or the operating system blocks a script, stop and explain. Do not bypass security alerts. The [Finder route](README.md#start-here) is always available.

### 1. Check the download

Confirm the download came from **Jaya-Hoyt/mac-codex-starter**. Check that it contains Start.command, Start Here.pdf and My First Codex Project. Inspect [the script](Start.command) first. Open a fresh Terminal window and type `cd` followed by a space. Drag the extracted folder from Finder into Terminal and press Return. This avoids guessing the path, including when there are spaces or a duplicate download. Check the current folder before proceeding.

```sh
pwd
./Start.command --check
```

The check reports the Mac version and looks for ChatGPT. If the app is missing, pause for the owner to install the [official download](https://chatgpt.com/download/) and sign in privately. Avoid entering commands into any existing session.

### 2. Make the first project

With permission, run the following. It copies two example files into **My First Codex Project** under Home. It refuses to overwrite an edited project.

```sh
./Start.command --setup
```

In ChatGPT, select **Codex** and open that local folder. Use a new chat.

> Read Picnic.txt and create Checklist.txt here. Group tasks under Buy, Pack and Check. Remove duplicates. Leave the original alone.

Run `./Start.command --verify` in the original Terminal window. Confirm in Finder that the new checklist mentions the blanket once while the original mentions it twice. If the owner chose a different folder, check the files in Finder instead.

### 3. Add Git if wanted

Git remembers changes on a computer. GitHub can store a copy online. Neither is required for the first project.

```sh
./Start.command --git
```

If Apple Git is missing, explain that the next command asks macOS for Apple's Command Line Tools, including Git. It may take time and disk space. Only run it after the owner agrees.

```sh
./Start.command --install-git
```

Let the owner handle the Apple dialog and license privately. Wait for completion, then run `./Start.command --git` again. Look for a Git version. If the check still fails, use [Apple’s installation guide](https://developer.apple.com/documentation/xcode/installing-the-command-line-tools/). Don't reset an existing developer tools selection.

### 4. Make a private GitHub copy if wanted

1. **Account.** Explain that the person needs a personal account with an email address they control. Show [GitHub's account guide](https://docs.github.com/en/account-and-profile/how-tos/account-management/creating-an-account-on-github). Stop screen assistance and listening before the sign-up or sign-in form. The owner completes all private steps alone. Resume only when they ask and sensitive content is gone.
2. **Visibility.** Explain that [forks of a public repository are public](https://docs.github.com/en/pull-requests/reference/forks). For personal use, create an independent [private copy from the template](https://github.com/Jaya-Hoyt/mac-codex-starter/generate). A template starts a separate history and does not automatically sync with this starter.
3. **Destination.** On the starter's GitHub page choose **Use this template → Create a new repository**. Select the owner's personal account, a name such as **my-mac-starter**, and **Private**. Keep only the default branch. Show the owner the exact destination and visibility. Wait for confirmation before creating the repository. If Private isn't available, stop.
4. **Verify.** Check the **Private** badge and owner on the new repository. You now have an online copy of the generic starter. No local files have been uploaded. Keep the practice folder, account details and personal documents separate. See [GitHub template instructions](https://docs.github.com/en/repositories/creating-and-managing-repositories/creating-a-repository-from-a-template).
5. **Optional local copy.** If GitHub CLI is already set up, check the active user with `gh api --hostname github.com user --jq .login`. Stop for the owner if authentication is needed. Replace OWNER and REPO below with the approved account and repository. Verify the response says Private and the name matches before cloning. Use a new folder in Home. Stop if the destination exists or is a fork. Never paste credentials into a URL.

```sh
gh repo view github.com/OWNER/REPO --json nameWithOwner,visibility,isFork
cd "$HOME"
gh repo clone https://github.com/OWNER/REPO
```

If GitHub CLI is absent, the online copy is enough. The owner can use GitHub's **Code → Download ZIP** for a separate snapshot. A ZIP has no automatic synchronization. Skip pushing or publishing changes during setup.

### 5. Try more control if wanted

In the Terminal window for the extracted starter, run `./Start.command --guide` for a short reminder. Use the [Calculator](README.md#let-codex-try-one-app) or [phone](README.md#ask-from-your-phone) instructions. The owner reviews each permission personally. End screen assistance before pairing. A connected device can direct work on the Mac. Do not enable automatic login, change sleep settings, or install a remote desktop service.

Finish by telling the owner what worked, what changed, and which choices they skipped. Close only windows you created, and only with permission.
