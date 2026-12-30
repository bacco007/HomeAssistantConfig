#!/usr/bin/env sh

pip install yamllint yamlfix --break-system-packages
yamllint . > yamlint_errors.txt
python3 /config/ha_yamlfix.py --apply