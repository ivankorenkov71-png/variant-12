#!/bin/sh
project_dir=$(CDPATH= cd -- "$(dirname -- "$0")" && pwd) || exit 1
PYTHONPATH="$project_dir/src${PYTHONPATH:+:$PYTHONPATH}" \
    exec python3 -m config_lang "$@"
