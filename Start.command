#!/bin/zsh -f
# Default setup is local. Only --install-git can request an Apple installer dialog.
emulate -LR zsh
setopt ERR_EXIT NO_UNSET PIPE_FAIL NO_CLOBBER
umask 077

fail() { print -u2 -r -- "Stopped. $1"; exit 1; }
usage() {
  print -r -- 'Start.command            Ask before creating a practice folder.
Start.command --check    Show Mac and ChatGPT readiness. No changes.
Start.command --setup    Create the practice folder in your home folder.
Start.command --git      Check for Git and show the next step.
Start.command --install-git  Request Apple’s developer tools if Git is missing.
Start.command --guide    Show the optional control walkthroughs. No changes.
Start.command --verify   Look for the practice result. No changes.
Start.command --help     Show this guide.'
}
(( $# <= 1 )) || { usage; exit 2; }
mode=${1:---guided}
case "$mode" in
  --help|-h) usage; exit 0 ;;
  --guided|--check|--setup|--git|--install-git|--guide|--verify) ;;
  *) usage; exit 2 ;;
esac

[[ "$(/usr/bin/uname -s)" == Darwin ]] || fail 'This starter is for macOS.'
[[ -n ${HOME:-} && "$HOME" == /* && "$HOME" != / && -d "$HOME" && ! -L "$HOME" ]] ||
  fail 'Use a regular Mac home folder, or follow Start Here.pdf instead.'
readonly label='My First Codex Project'
readonly source_dir="${0:A:h}/$label"
readonly target="$HOME/$label"
readonly result="$target/Checklist.txt"
readonly -a files=('AGENTS.md' 'Picnic.txt')

report() {
  local version major app bundle found=no
  version=$(/usr/bin/sw_vers -productVersion)
  major=${version%%.*}
  print -r -- "macOS $version"
  if (( major < 14 )); then
    print -r -- 'Check the desktop app requirements before continuing. This Mac may need an update.'
  elif (( major < 26 )); then
    print -r -- 'Skydive requires macOS 26 or newer. You can still try the folder exercise in Codex.'
  else
    print -r -- 'This macOS version meets the Skydive version requirement. Availability depends on your account.'
  fi
  for app in '/Applications/ChatGPT.app' "$HOME/Applications/ChatGPT.app"; do
    [[ -d "$app" ]] || continue
    bundle=$(/usr/bin/plutil -extract CFBundleIdentifier raw "$app/Contents/Info.plist" 2>/dev/null) || continue
    if [[ "$bundle" == com.openai.codex ]]; then
      found=yes
      break
    fi
  done
  if [[ "$found" == yes ]]; then
    print -r -- 'Found the ChatGPT desktop app. Open it and look for Codex.'
  else
    print -r -- 'Could not confirm the new app in Applications. Check Finder or use https://chatgpt.com/download/'
  fi
  print -r -- 'Sign in privately. This check cannot see your account, app permissions or paired devices.'
}

git_help() {
  # Avoid the macOS Git shim until a working developer directory is present.
  if /usr/bin/xcode-select --print-path >/dev/null 2>&1 &&
     /usr/bin/xcrun --find git >/dev/null 2>&1; then
    /usr/bin/git --version || fail 'Git needs attention. Stop and check Apple’s developer tools.'
    print -r -- 'Git is ready. You can keep a local history or make a private copy on GitHub.'
  elif [[ "$mode" == --install-git ]]; then
    print -r -- 'Asking macOS for Command Line Tools. Review the Apple dialog yourself.'
    /usr/bin/xcode-select --install ||
      fail 'The installer could not start. Check Software Update or follow the Apple guide in SKYDIVE.md.'
    print -r -- 'Wait until installation finishes, then run ./Start.command --git to check it.'
    return 0
  else
    print -r -- 'Apple Git is unavailable. If you want it, run ./Start.command --install-git.'
    print -r -- 'You can also create a private copy on GitHub without installing Git.'
  fi
  print -r -- 'Create a private copy at https://github.com/Jaya-Hoyt/mac-codex-starter/generate'
  print -r -- 'Choose your own account and Private. A fork of the public starter stays public.'
}

guide() {
  /bin/cat <<'GUIDE'

Pick a walkthrough. You decide what access to allow in the app.
Hide private windows first. Stop before private prompts or pairing.

1. Get help from Skydive
   On macOS 26 or newer, look for Skydive beside your ChatGPT profile.
   Try this request. Show me where my home folder is in Finder. Let me click.
   To stop the action, press Esc twice within one second.

2. Try app control
   In ChatGPT, look under Settings > Computer use > Control > Any App.
   Screen Recording lets the app see. Accessibility lets it control apps.
   Review the prompts yourself. In a separate chat ask Codex to use
   Computer Use in Calculator only to multiply 18 by 7. Look for 126.

3. Connect your own phone
   In ChatGPT, choose Settings > Connections > Control this Mac or PC.
   Pair privately. Use the same account and workspace on both devices.
   On your phone choose Codex or Remote, then this Mac and the project.
   Ask which item repeats in Picnic.txt. Keep the app open and Mac awake.

If an option is missing, see Start Here.pdf for links and requirements.
GUIDE
}

verify() {
  [[ -d "$target" && ! -L "$target" ]] || fail 'No practice folder found in Home. Check its name and location in Finder.'
  [[ -f "$result" && ! -L "$result" && -s "$result" ]] ||
    fail 'No completed Checklist.txt found. Try the first request in Start Here.pdf.'
  print -r -- 'Found a nonempty Checklist.txt. Open it and check that the blanket appears once.'
}

setup() {
  local item
  [[ -d "$source_dir" && ! -L "$source_dir" ]] || fail 'Extract the full ZIP and keep the example folder beside this script.'
  for item in "${files[@]}"; do
    [[ -f "$source_dir/$item" && ! -L "$source_dir/$item" && -s "$source_dir/$item" ]] ||
      fail 'The example is incomplete. Download and extract a fresh copy.'
  done
  [[ ! -L "$target" ]] || fail 'The destination is a link. Choose a separate folder in Finder.'
  if [[ -e "$target" ]]; then
    [[ -d "$target" ]] || fail 'That name is already in use. Your file is unchanged.'
    for item in "${files[@]}"; do
      [[ -f "$target/$item" && ! -L "$target/$item" ]] &&
        /usr/bin/cmp -s "$source_dir/$item" "$target/$item" ||
        fail 'A different or edited project is already there. Your files are unchanged. Use Finder to choose another location.'
    done
    print -r -- 'The practice folder is already in Home. Nothing was replaced.'
  else
    [[ ! -e "$HOME/.git" && ! -L "$HOME/.git" ]] ||
      fail 'Home is a Git workspace. Use Finder to put the practice folder in a private location outside Git.'
    /bin/mkdir -m 700 "$target" || fail 'Could not create the folder. Use Finder to check Home.'
    for item in "${files[@]}"; do
      /bin/cat "$source_dir/$item" > "$target/$item" ||
        fail 'A copy failed. Check the new folder in Finder before trying again.'
      /usr/bin/cmp -s "$source_dir/$item" "$target/$item" ||
        fail 'A copy could not be verified. Inspect the new folder in Finder.'
    done
    print -r -- 'Created a private practice folder. The download is unchanged.'
  fi
  print -r -- 'In Finder choose Go > Home. In ChatGPT choose Codex and open My First Codex Project.'
  print -r -- 'Try this request'
  print -r -- 'Read Picnic.txt and create Checklist.txt here. Group tasks under Buy, Pack and Check. Remove duplicates. Leave the original alone.'
}

case "$mode" in
  --check) report ;;
  --git|--install-git) git_help ;;
  --guide) guide ;;
  --verify) verify ;;
  --setup) report; setup ;;
  --guided)
    report
    [[ -t 0 ]] || exit 0
    print
    print -r -- 'Create My First Codex Project in your home folder? This adds two example files.'
    read -r 'reply?Type yes to continue, or press Return to skip. ' || exit 0
    if [[ "${reply:l}" == yes ]]; then
      setup
      print
      read -r 'more?Show optional Skydive, app and phone instructions? Type yes or press Return to finish. ' || exit 0
      if [[ "${more:l}" == yes ]]; then guide; fi
    else
      print -r -- 'Skipped. No files changed.'
    fi
    ;;
esac
