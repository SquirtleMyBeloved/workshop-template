#!/bin/bash

set -uo pipefail
shopt -s nullglob

exercises=(../../exercises/*)
if ((${#exercises[@]} == 0)); then
	echo "No exercises found"
	exit 1
fi

echo "----------------------------------------"
echo "                checker                 "
echo "----------------------------------------"

failures=0

for dir in "${exercises[@]}"; do

	name=$(basename "$dir")

	echo "$name"

	mkdir -p "../../outputs/""$name"""

	if ! make -C "$dir/src" -s build; then
		echo " - BUILD FAIL"
		failures=$((failures + 1))
		continue
	fi

	for test in "../../inputs/""$name"""/*; do
		if [[ -f "$test" ]]; then
			make -C "$dir/src" -s run < "$test" > "../../outputs/$name/$(basename "$test")"

			if diff -q "../../references/$name"/"$(basename "$test")" "../../outputs/$name/$(basename "$test")"; then
				echo " - $(basename "$test") - PASS"
			else
				echo " - $(basename "$test") - FAIL"
				failures=$((failures + 1))
			fi
		fi
	done
done

echo "Failures: $failures"
exit 0
