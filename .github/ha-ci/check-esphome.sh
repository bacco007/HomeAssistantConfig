#!/usr/bin/env bash
set -euo pipefail
test -d esphome
test -f esphome/secrets_fake.yaml
if [[ -e esphome/secrets.yaml || -L esphome/secrets.yaml ]]; then
  echo "::error::esphome/secrets.yaml already exists; use a clean CI checkout"
  exit 1
fi
cp esphome/secrets_fake.yaml esphome/secrets.yaml
shopt -s nullglob
passed=0
failed=0
# Only top-level device files; reusable packages belong in subdirectories.
# Optional explicit list: one device path (relative to repo) per line.
files=()
if [[ -f .github/ha-ci/esphome-devices.txt ]]; then
  while IFS= read -r file || [[ -n "$file" ]]; do
    [[ -z "$file" || "$file" == \#* ]] && continue
    [[ "$file" == esphome/* && -f "$file" ]] || { echo "::error::Invalid device path: $file"; exit 1; }
    files+=("$file")
  done < .github/ha-ci/esphome-devices.txt
else
  files=(esphome/*.yaml esphome/*.yml)
fi
for file in "${files[@]}"; do
  case "$(basename "$file")" in
    secrets.yaml|secrets.yml|secrets_fake.yaml|secrets_fake.yml|fake_secrets.yaml|fake_secrets.yml) continue ;;
  esac
  echo "::group::Validating $file"
  if esphome config "$file"; then
    passed=$((passed + 1))
  else
    failed=$((failed + 1))
    echo "::error file=$file::ESPHome validation failed"
  fi
  echo "::endgroup::"
done
{
  echo "## ESPHome configuration"
  echo "| Result | Count |"
  echo "|---|---:|"
  echo "| Passed | $passed |"
  echo "| Failed | $failed |"
} >> "${GITHUB_STEP_SUMMARY:-/dev/stdout}"
if (( passed + failed == 0 )); then
  echo "::error::No ESPHome configurations validated"
  exit 1
fi
(( failed == 0 ))
