#!/usr/bin/env bash
# A terminal version of the GitHub profile. No downloads or setup.
set -eu

case "${1:-}" in
  --cube)
    here="$(cd -- "$(dirname -- "${BASH_SOURCE[0]}")" && pwd)"
    exec python3 "$here/cube.py"
    ;;
  '') ;;
  *)
    printf 'Usage: %s [--cube]\n' "$0" >&2
    exit 2
    ;;
esac

green='' cyan='' reset=''
if [[ -t 1 && ${TERM:-dumb} != dumb && -z ${NO_COLOR+x} ]]; then
  green=$'\e[1;92m'
  cyan=$'\e[1;96m'
  reset=$'\e[0m'
fi

printf '%s>_ %sHamza Javed Gujjar%s\n\n' "$green" "$cyan" "$reset"
for row in 'Python  Bash  Git' 'HTML  CSS  JavaScript' 'React  Node.js  VS Code'; do
  printf '%s>>%s %s\n' "$green" "$reset" "$row"
done
printf '\n%shttps://github.com/hamzajavedgujjar%s\n' "$cyan" "$reset"
