key="$RUNNER_TEMP/aur-key"
known="$RUNNER_TEMP/pi-roam-bin-aur-known-hosts"
trap 'rm -f "$key" "$known"' EXIT
umask 077
printf '%s\n' "$AUR_SSH_PRIVATE_KEY" > "$key"
unset AUR_SSH_PRIVATE_KEY
chmod 600 "$key"
ssh-keyscan -4 -t ed25519 aur.archlinux.org 2>/dev/null > "$known"
fingerprint="$(ssh-keygen -lf "$known" -E sha256 | awk 'NR == 1 {print $2}')"
[[ "$fingerprint" == 'SHA256:RFzBCUItH9LZS0cKB5UE6ceAYhBD5C8GeOBip8Z11+4' ]] || {
  echo 'Unexpected AUR SSH host fingerprint' >&2
  exit 1
}
export GIT_SSH_COMMAND="ssh -o BatchMode=yes -o StrictHostKeyChecking=yes -i $key -o UserKnownHostsFile=$known -o IdentitiesOnly=yes"
umask 022
