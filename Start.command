#!/bin/zsh -f
# Default setup is local. Only --install-git can request an Apple installer dialog.
emulate -LR zsh
setopt ERR_EXIT NO_UNSET PIPE_FAIL NO_CLOBBER
umask 077

fail() { print -u2 -r -- "Stopped. $1"; exit 1; }

usage() {
  print -r -- 'Start.command             Choose a project with a guided prompt.
Start.command --check     Check macOS and ChatGPT. No changes.
Start.command --status    Check project and example file names. No changes.
Start.command --jobs      Copy the blank Job Search folder to Home.
Start.command --setup     Copy the picnic exercise to Home.
Start.command --verify-jobs  Check for the job practice result. No changes.
Start.command --verify    Check for the picnic checklist. No changes.
Start.command --git       Check for Apple Git and show the next step.
Start.command --install-git  Request Apple’s developer tools if Git is missing.
Start.command --guide     Show optional control instructions. No changes.
Start.command --help      Show this guide.'
}
(( $# <= 1 )) || { usage; exit 2; }
mode=${1:---guided}
case "$mode" in
  --help|-h) usage; exit 0 ;;
  --guided|--check|--status|--jobs|--setup|--git|--install-git|--guide|--verify|--verify-jobs) ;;
  *) usage; exit 2 ;;
esac

[[ "$(/usr/bin/uname -s)" == Darwin ]] || fail 'This starter is for macOS.'
[[ -n ${HOME:-} && "$HOME" == /* && "$HOME" != / && -d "$HOME" && ! -L "$HOME" ]] ||
  fail 'Use a regular Mac home folder, or follow Start Here.pdf instead.'

readonly root="${0:A:h}"
readonly picnic='My First Codex Project'
readonly jobs='Job Search'
readonly -a picnic_files=('AGENTS.md' 'Picnic.txt')
readonly -a job_files=(
  'AGENTS.md' 'START HERE.txt' 'Practice.txt'
  'Applications/About.txt' 'Source/About.txt' 'Ready/About.txt'
  '.agents/skills/find-openings/SKILL.md'
  '.agents/skills/tailor-a-resume/SKILL.md'
  '.agents/skills/prepare-an-application/SKILL.md'
)
readonly picnic_prompt='Read Picnic.txt and create Checklist.txt here. Group tasks under Buy, Pack and Check. Remove duplicates. Leave the original alone.'
readonly jobs_prompt='Read only Practice.txt. Create Practice result.txt here with the event name, one supported résumé bullet and one qualification that needs evidence. Use no websites.'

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
    print -r -- 'Apple Git is ready. Keep personal documents outside any repository.'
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
   Choose Stop to end the task. Mute the microphone to stop listening.

2. Try app control
   In ChatGPT, look under Settings > Computer use > Control > Any App.
   Screen Recording lets the app see. Accessibility lets it control apps.
   Review the prompts yourself. In a separate chat ask Codex to use
   Computer Use in Calculator only to multiply 18 by 7. Look for 126.

3. Connect your own phone
   In ChatGPT, choose Settings > Connections > Control this Mac or PC.
   Pair privately. Use the same account and workspace on both devices.
   On your phone choose Codex or Remote, then this Mac and the project.
   Ask about the event in Practice.txt or the repeated item in Picnic.txt.
   Leave the Mac awake and online with ChatGPT running.

If an option is missing, see Start Here.pdf for links and requirements.
GUIDE
}

# Only accept fixed paths below a real directory. Check every component, including
# hidden directories, before inspecting, comparing or copying a file.
regular_file() {
  local parent="$1" rel="$2" component
  [[ ! -L "$parent" && -d "$parent" ]] || return 1
  local -a parts
  parts=("${(@s:/:)rel}")
  for component in "${parts[@]}"; do
    parent="$parent/$component"
    [[ ! -L "$parent" ]] || return 1
  done
  [[ -f "$parent" && -s "$parent" ]]
}

describe() {
  local label="$1" result="$2" dir="$HOME/$1" item
  shift 2
  if [[ -L "$dir" ]]; then
    print -r -- "$label — link detected. Leave this path alone."
  elif [[ ! -e "$dir" ]]; then
    print -r -- "$label — not set up in Home."
  else
    for item in "$@"; do
      if ! regular_file "$dir" "$item"; then
        print -r -- "$label — different or incomplete folder. Keep it and check in Finder."
        return 0
      fi
    done
    if regular_file "$dir" "$result"; then
      print -r -- "$label — starter files and a nonempty result found. Check it in Finder."
    else
      print -r -- "$label — starter files found. Try the example in Codex."
    fi
  fi
}

copy_project() {
  local label="$1" prompt_text="$2" source_dir="$root/$1" target="$HOME/$1" item
  shift 2
  for item in "$@"; do
    regular_file "$source_dir" "$item" ||
      fail 'The example is incomplete or linked. Use a fresh copy of the entire starter.'
  done
  [[ ! -L "$target" ]] || fail 'The destination is a link. Leave it alone and use a different folder in Finder.'
  if [[ -e "$target" ]]; then
    [[ -d "$target" ]] || fail 'That name is already in use. Your file is unchanged.'
    for item in "$@"; do
      regular_file "$target" "$item" &&
        /usr/bin/cmp -s "$source_dir/$item" "$target/$item" ||
        fail 'An edited or different project is already there. Keep it. Check the folder in Finder before continuing.'
    done
    print -r -- 'The starter files are already in Home. Nothing was replaced.'
  else
    [[ ! -e "$HOME/.git" && ! -L "$HOME/.git" ]] ||
      fail 'Home is a Git workspace. Choose a private location outside Git in Finder.'
    /bin/mkdir -m 700 "$target" || fail 'Could not create the folder. Check Home in Finder.'
    for item in "$@"; do
      if [[ "$item" == */* ]]; then
        /bin/mkdir -p "$target/${item:h}" || fail 'Check the new project folder in Finder.'
      fi
      /bin/cat "$source_dir/$item" > "$target/$item" || fail 'Copy incomplete. Keep the folder and inspect it in Finder.'
      regular_file "$target" "$item" && /usr/bin/cmp -s "$source_dir/$item" "$target/$item" ||
        fail 'Copy incomplete. Inspect the project in Finder before continuing.'
    done
    print -r -- "Created $label under Home. The download is unchanged."
  fi
  print -r -- "In ChatGPT choose Codex and open the local $label folder in Home."
  print -r -- 'For a new exercise, try this request'
  print -r -- "$prompt_text"
}

case "$mode" in
  --check) report ;;
  --status)
    describe "$jobs" 'Practice result.txt' "${job_files[@]}"
    describe "$picnic" 'Checklist.txt' "${picnic_files[@]}"
    print -r -- 'Only file presence was checked. Confirm app access, sign-in and phone pairing separately.'
    ;;
  --git|--install-git) git_help ;;
  --guide) guide ;;
  --verify)
    regular_file "$HOME/$picnic" 'Checklist.txt' ||
      fail 'No nonempty Checklist.txt found. Check the project location in Finder.'
    print -r -- 'Found a nonempty Checklist.txt. Check that the blanket appears once.'
    ;;
  --verify-jobs)
    regular_file "$HOME/$jobs" 'Practice result.txt' ||
      fail 'No nonempty Practice result.txt found. Check the project location in Finder.'
    print -r -- 'Check Practice result.txt for Bluebird Book Fair, 12 volunteers and unconfirmed grant experience.'
    ;;
  --setup) report; copy_project "$picnic" "$picnic_prompt" "${picnic_files[@]}" ;;
  --jobs) report; copy_project "$jobs" "$jobs_prompt" "${job_files[@]}" ;;
  --guided)
    report
    [[ -t 0 ]] || exit 0
    print
    print -r -- 'Choose a local folder to create in Home. No account or upload is needed.'
    print -r -- '1   Job Search with a fictional example'
    print -r -- '2   My First Codex Project with a picnic note'
    read -r 'reply?Type 1 or 2 and press Return. Press Return alone to skip. ' || exit 0
    case "$reply" in
      1) copy_project "$jobs" "$jobs_prompt" "${job_files[@]}" ;;
      2) copy_project "$picnic" "$picnic_prompt" "${picnic_files[@]}" ;;
      *) print -r -- 'Skipped. No files changed.'; exit 0 ;;
    esac
    print
    read -r 'more?Show phone and app control steps? Type yes or press Return to finish. ' || exit 0
    if [[ "${more:l}" == yes ]]; then guide; fi
    ;;
esac
