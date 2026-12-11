#!/bin/bash

set -euo pipefail

for dir in ../../exercises/*; do
	if [[ -d "$dir" ]]; then
		mkdir -p ../../inputs/"$(basename "$dir")"

		if [[ ! -e ../../inputs/"$(basename "$dir")"/input.txt ]]; then
			touch ../../inputs/"$(basename "$dir")"/input.txt
		fi
	fi
done

