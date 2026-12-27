#!/usr/bin/env bash
set -euo pipefail
channel="${1:?Specify installed, stable or beta}"
case "$channel" in
  installed)
    test -s .HA_VERSION
    version="$(tr -d '\r\n' < .HA_VERSION)"
    if [[ ! "$version" =~ ^[0-9]{4}\.[0-9]{1,2}\.[0-9]+([a-z][a-z0-9.]*)?$ ]]; then
      echo "::error::Invalid .HA_VERSION"
      exit 1
    fi
    ;;
  stable|beta) version="$channel" ;;
  *) echo "::error::Unknown channel"; exit 1 ;;
esac
test -f configuration.yaml
test -f fake_secrets.yaml
# Never use real credentials in CI.
if [[ -e secrets.yaml || -L secrets.yaml ]]; then
  echo "::error::secrets.yaml already exists; use a clean CI checkout"
  exit 1
fi
cp fake_secrets.yaml secrets.yaml
touch home-assistant.log
image="ghcr.io/home-assistant/home-assistant:$version"
docker pull "$image"
docker run --rm --entrypoint python "$image" -m homeassistant --version
docker run --rm \
  --volume "$PWD:/config" --workdir /config \
  --entrypoint python "$image" \
  -m homeassistant --config /config --script check_config
