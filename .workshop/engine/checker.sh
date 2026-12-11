#!/bin/bash

set -euo pipefail

echo "----------------------------------------"
echo "                checker                 "
echo "----------------------------------------"


for dir in ../../exercises/*; do

	name=$(basename "$dir")

	echo "$name"

	mkdir -p "../../outputs/$name"

	for test in "../../inputs/$name"/*; do
		if [[ -f "$test" ]]; then
			make -C "$dir/src" -s run < "$test" > "../../outputs/$name/$(basename "$test")"

			if diff -q "../../references/$name"/"$(basename "$test")" "../../outputs/$name/$(basename "$test")"; then
				echo " - $(basename "$test") - PASS" 
			else
				echo " - $(basename "$test") - FAIL"
			fi
		fi
	done
done