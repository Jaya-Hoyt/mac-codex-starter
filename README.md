# Mac starter for Codex and Skydive

Turn a messy picnic note into a checklist. Then try controlling one app on your Mac or sending a request from your phone.

**[Set up with Skydive](SKYDIVE.md)** · **[Download the starter ZIP](https://github.com/Jaya-Hoyt/mac-codex-starter/archive/refs/heads/main.zip)** · [Read Start Here](Start%20Here.pdf) · [Get the ChatGPT desktop app](https://chatgpt.com/download/)

This independent guide is for someone using their own Mac. The first exercise works without Terminal, a GitHub account, an API key, or screen access. You'll need the desktop app, an internet connection and an account with access to Codex. The practice folder setup works offline.

## Let Skydive run the setup

If you have Skydive, open the extracted starter folder in Finder. Use [the guided setup prompt](SKYDIVE.md#give-skydive-this-prompt) to have Skydive run the checks and help you choose the next step. You handle private prompts and permissions. Prefer to do it yourself? Follow the steps below.

## Start here

1. **Open the download.** In Finder, open Downloads. Double-click the ZIP if it hasn't already expanded. Open the folder and read **Start Here.pdf**.
2. **Keep the practice folder.** In Finder, select **My First Codex Project**, choose **Edit → Copy**, then **Go → Home** and **Edit → Paste**. If a folder already exists, keep your work and use a different name. Alternatively, let the [optional script](#optional-setup-script) do the copying.
3. **Open the folder in Codex.** Install or update [ChatGPT for Mac](https://chatgpt.com/download/) and sign in privately. Select **Codex** in the app, open **My First Codex Project** on this Mac, and start a new chat. If the app asks which folder to use, choose only that folder. [OpenAI quickstart](https://learn.chatgpt.com/docs/quickstart)
4. **Paste this request.**

> Read Picnic.txt and create Checklist.txt here. Group tasks under Buy, Pack and Check. Remove duplicates. Leave the original alone.

Open **Checklist.txt** in Finder. The blanket should appear once. Check that the original note still mentions it twice. You've just given Codex a task and verified the result yourself.

The other file, [AGENTS.md](My%20First%20Codex%20Project/AGENTS.md), is a short note about how you'd like Codex to help inside this project. Read or edit it in a text editor. It guides behavior and cannot enforce access limits. Start a fresh chat after editing it. [How project instructions work](https://learn.chatgpt.com/docs/agent-configuration/agents-md)

## Choose what to try next

All three options are independent. Keep the folder exercise if it's all you need. Feature availability varies by account, region and workspace.

### Have Skydive show you around

On macOS 26 or later, look beside your profile in the ChatGPT sidebar for **Skydive**. If available, it can point to things and act while you watch. Before starting, hide private windows and notifications. Review requests for screen recording and control yourself. Start by typing. Voice mode also uses the microphone and can act while you're speaking.

> Walk me through finding My First Codex Project in Finder. Point out one step at a time. Let me do the clicking. Stay in Finder and leave my settings alone.

Choose **Stop** or press **Esc twice within one second** to end the action. Use the waveform to stop listening. Stop before passwords, verification, payments or permission prompts. If Skydive is missing, update the app and check [availability and controls](https://learn.chatgpt.com/docs/features/skydive). You can ask Codex for one written step at a time instead.

### Let Codex try one app

In ChatGPT, open **Settings → Computer use**. If you want desktop control, look under **Control → Any App** for **Install** or the switch. Some versions show a Computer Use plugin. Only proceed if you're comfortable letting the app see and control your screen. Review the macOS prompts for Screen Recording and Accessibility yourself. Inside ChatGPT, approve only the intended app for this exercise and avoid permanent approvals.

Start a separate chat outside the practice folder. Try this with Calculator visible.

> Use Computer Use in Calculator only. Multiply 18 by 7, leave the result on screen, then stop.

Look for **126**. Stop the task if it opens another app. You can turn Computer Use off in ChatGPT and review app permissions under **System Settings → Privacy & Security**. Leave locked use off for this exercise. [Computer Use guide](https://learn.chatgpt.com/docs/computer-use)

### Ask from your phone

Use only devices you own and trust. A paired device can direct work on the Mac with the Mac's available files and tools. Skip pairing on shared computers.

1. Open the current ChatGPT app on both devices with the same account and workspace. On the Mac, open **Settings → Connections → Control this Mac or PC**. Choose **Set up** or **Add** if available. Pause any screen-sharing assistance and complete pairing privately.
2. On the phone, open **Codex** (sometimes **Remote**). Choose your Mac and the practice project. Ask *Which item appears twice in Picnic.txt? Don't change any files.* The answer is **the blanket**.
3. Keep the Mac awake, online and signed in with the app open. If the Mac goes offline, check it locally. A restart may need a person at the keyboard. Review or remove paired devices under **Connections**. [Remote connections guide](https://learn.chatgpt.com/docs/remote-connections)

## Want your own GitHub copy?

Choose [Use this template](https://github.com/Jaya-Hoyt/mac-codex-starter/generate) and **Private** for a personal copy. A [fork of this project is public](https://docs.github.com/en/pull-requests/reference/forks). The [Git and GitHub walkthrough](SKYDIVE.md#3-add-git-if-wanted) covers Apple's Git installer, creating your own account privately and verifying the new repository. Keep personal files outside the checkout.

## Optional setup script

Open [Start.command](Start.command) as text to inspect it. Double-click it in Finder if you'd like help copying the project. It opens Terminal and asks before creating anything. If macOS blocks it, use the Finder steps above. Leave your Mac's security settings intact.

The default setup reports the macOS version and looks for the current ChatGPT app in the system and user Applications folders. It checks only the app identifier. You still need to check the source of your download and review your account and permissions. It creates only **~/My First Codex Project** with the two starter files. It preserves existing work, runs without administrator access and never downloads software, signs in, grants permissions, changes sleep or network settings, or starts a remote service. The separate `--install-git` option can request Apple’s Command Line Tools installer. Review the macOS dialog yourself.

For people comfortable in Terminal, run these from the extracted folder.

```sh
./Start.command --check
./Start.command --setup
./Start.command --guide
# After the practice task
./Start.command --verify
```

Run `./Start.command --git` to check for Apple Git without requesting an installer. The last command in the block checks for a nonempty Checklist.txt in the default project. It leaves the content check to you. For a different folder name, check the result in Finder.

## If you get stuck

- **No Codex or Desktop app?** Check the [Mac requirements](https://help.openai.com/en/articles/9275200-downloading-the-chatgpt-macos-app) and the selected account and workspace. The app requires macOS 14 or later. [Intel support ends January 15, 2027](https://help.openai.com/en/articles/20001756-end-of-intel-mac-support-for-chatgpt-and-codex).
- **Codex can't see the note?** Check that you opened the actual project folder on the Mac. A cloud session may not see your local files. Avoid granting access to your whole home folder.
- **Want to start over?** Keep any files you want, then move the practice folder to Trash in Finder. The starter installs no background software or global Codex settings. Review any optional app permissions and paired devices separately.
- **Testing a change?** On macOS with Python 3.9 or newer, run `python3 -B -m unittest discover -s tests -v`. The tests use temporary folders. They do not exercise live account features.

This community project is unaffiliated with OpenAI and Apple.
