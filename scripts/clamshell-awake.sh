#!/bin/bash
# Keep the Mac awake with the lid closed until interrupted or battery is at 20%.
# For manual use by the Mac owner. Read "Optional keep-awake script" in MANUAL.md first.
# This uses an undocumented system-wide setting. A crash or forced kill can
# leave it enabled; restore with: sudo pmset -a disablesleep 0
PATH=/usr/bin:/bin:/usr/sbin:/sbin
set -u
sleep_state() { ioreg -r -c IOPMrootDomain | awk '/"SleepDisabled"/ {print $NF; exit}'; }
check_power() {
  local status percent
  status=$(pmset -g batt) || { echo "Cannot read power status."; return 1; }
  case "$status" in
    *"Now drawing from 'AC Power'"*) return 0 ;;
    *"Now drawing from 'Battery Power'"*)
      percent=$(printf '%s\n' "$status" | grep InternalBattery | sed -n 's/.*[[:space:]]\([0-9][0-9]*\)%;.*/\1/p' | head -n 1)
      case "$percent" in
        ""|*[!0-9]*) echo "Cannot read battery percentage."; return 1 ;;
      esac
      if [ "$percent" -le 20 ]; then
        echo "Battery is $percent%; restoring normal sleep."
        return 1
      fi
      return 0 ;;
    *) echo "Unknown power source; restoring normal sleep."; return 1 ;;
  esac
}
if [ "$(id -u)" -ne 0 ]; then
  echo "Run this script with sudo in a terminal."
  exit 1
fi
if [ "$(sleep_state)" != "No" ]; then
  echo "SleepDisabled is already on or unreadable; no change made."
  exit 1
fi
if ! check_power; then
  echo "Not starting."
  exit 1
fi
cleanup() {
  echo "Restoring normal sleep..."
  if ! pmset -a disablesleep 0; then
    echo "Could not restore sleep. Run: sudo pmset -a disablesleep 0"
  elif [ "$(sleep_state)" != "No" ]; then
    echo "Could not verify sleep was restored. Check: ioreg -r -c IOPMrootDomain | grep SleepDisabled"
  fi
}
trap cleanup EXIT
trap 'exit 1' HUP INT TERM
if ! pmset -a disablesleep 1; then
  echo "Could not enable the sleep override."
  exit 1
fi
if [ "$(sleep_state)" != "Yes" ]; then
  echo "Could not verify the sleep override."
  exit 1
fi
echo "Sleep override enabled. Keep this terminal open; Ctrl-C stops it."
echo "Battery is checked every 30 seconds; normal sleep is restored at 20% on battery."
while check_power; do
	sleep 30 || exit 1
done
