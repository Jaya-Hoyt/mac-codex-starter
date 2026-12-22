# Set up your Mac with Skydive

Open Skydive in ChatGPT on your Mac. Give it **one sentence**.

> Use https://github.com/Jaya-Hoyt/mac-codex-starter to set up my Mac.

You can add “for job hunting from my phone.” No need to find a ZIP, install Git or create a GitHub account first. If Skydive can't open the link itself, show it this page in ChatGPT's built-in browser.

**Before starting** — you need a signed-in Mac, the [ChatGPT desktop app](https://chatgpt.com/download/), macOS 26 or newer and [access to Skydive](https://help.openai.com/en/articles/20001745-using-skydive-on-mac-and-windows). Choose Skydive beside your profile. Hide private windows and review screen and control permissions yourself. **Stop** ends the task. Mute the microphone to stop listening. Without Skydive, use [the Finder guide](Start%20Here.pdf).

## Guide the setup from here

When someone asks for setup, walk them through the steps below. **Start with their goal, even if nothing is downloaded.** Handle the clicks, downloads, typing and checks they approve. Explain one step at a time. If control is unavailable, point out the exact next click and wait. If setup pauses, use the [detailed walkthrough](SKYDIVE.md) to pick up where you left off.

### 1. Pick the result

If the person already named a goal, use it. Otherwise ask **“Would you like a job search workspace you can use from your phone, or a simple practice project?”** Offer phone access separately if they have not chosen it. On a return visit, check for existing work first and resume at the first unfinished step.

### 2. Get the starter

Explain that this adds a local project with examples and instructions. With permission, get the [starter ZIP from this repository](https://github.com/Jaya-Hoyt/mac-codex-starter/archive/refs/heads/main.zip) in the built-in browser. In Finder, open the new ZIP in Downloads if it has not expanded automatically. Check that the folder has **Start.command**, **SKYDIVE.md** and both project folders. No sign-in is needed for this download.

Choose **one** way to create the project. Keep it outside Downloads and any Git checkout.

- **Finder:** Copy just the chosen folder below. In Finder, choose **Go → Home** and paste. Never replace or merge an existing folder.
- **Terminal:** If the owner wants help running commands, inspect [Start.command](Start.command) first. Use a new Terminal window [in the extracted folder](SKYDIVE.md#bring-the-project-to-the-mac). Check `./Start.command --status` and run only the chosen setup command. If the Mac blocks the script, use Finder.

| Goal | Folder to open in Home | Optional command |
| --- | --- | --- |
| Job search | **Job Search** | `./Start.command --jobs` |
| Everyday practice | **My First Codex Project** | `./Start.command --setup` |

### 3. Prove it works in Codex

In ChatGPT select **Codex** and open the chosen folder **in Home on this Mac**. Start a new chat and use the matching request with the owner's permission. Leave any previous work in place.

**Job search**

> Read only Practice.txt. Create Practice result.txt here with the event name, one supported résumé bullet and one qualification that needs evidence. Use no websites.

Check the new file in Finder. It should name **Bluebird Book Fair**, mention **12 volunteers** and leave grant experience unconfirmed. The example is fictional.

**Everyday practice**

> Read Picnic.txt and create Checklist.txt here. Group tasks under Buy, Pack and Check. Remove duplicates. Leave the original alone.

Check the result in Finder. The blanket should appear once in the checklist and twice in the original.

### 4. Connect a phone if wanted

Use only personal, trusted devices. The Mac must stay awake and online with ChatGPT running. Use the same account and workspace on both devices. **Stop screen assistance before pairing.** The owner uses **ChatGPT → Settings → Connections → Control this Mac or PC → Set up** and completes pairing privately. On the phone, choose **Codex** or **Remote**, then this Mac and project.

From the phone, ask for the event in Practice.txt or the repeated item in Picnic.txt. Compare the answer with the Mac. Check that the cited file comes from the Mac project. See [phone setup and troubleshooting](https://learn.chatgpt.com/docs/remote-connections).

For longer remote sessions, the ZIP includes an [optional keep-awake script](MANUAL.md#optional-keep-awake-script). Leave it alone during setup and pairing. Only the Mac owner should run it.

### 5. Offer extras, then finish

- [Git, a private GitHub copy and app control](SKYDIVE.md#optional-tools) are separate choices. Ask before any install or online action. Public forks stay public. If you want to maintain your own instructions, Skydive can [check for updates from your private copy](GUIDANCE.md) with you.
- For jobs, open [START HERE.txt](Job%20Search/START%20HERE.txt). End screen assistance before using real documents. The owner can now ask Codex to interview them, find openings and tailor a copy of their résumé. Keep personal files outside Git. The applicant uploads, reviews and submits.
- Confirm the project location, the result actually checked and any unfinished step. To resume later, give Skydive this same link and say **“Continue my setup.”**

The owner handles all private prompts, sign-ins, permissions and account creation. Never erase the Mac, change security or sleep settings, publish personal files or install remote access tools.

[Manual steps and script reference](MANUAL.md) · [Skydive walkthrough](SKYDIVE.md) · [Download ZIP](https://github.com/Jaya-Hoyt/mac-codex-starter/archive/refs/heads/main.zip)

Independent community project. App features vary by account, region and workspace.
