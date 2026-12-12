#!/bin/bash

set -uo pipefail
shopt -s nullglob

exercises=(../../exercises/*)
if ((${#exercises[@]} == 0)); then
	echo "No exercises found"
	exit 1
fi

failures=0

for dir in "${exercises[@]}"; do

	mkdir -p ../../references/"$(basename "$dir")"

	for test in ../../inputs/"$(basename "$dir")"/*; do
		if [[ -f "$test" ]]; then
			if ! make -C "$dir/solution/" -s run < "$test" > ../../references/"$(basename "$dir")"/"$(basename "$test")"; then
				echo "Failed generating reference for $(basename "$dir") ($(basename "$test"))"
				rm -f "../../references/"$(basename "$dir")"/"$(basename "$test")""
				failures=$((failures + 1))
			fi
		fi
	done
done

exit $((failures > 0))
