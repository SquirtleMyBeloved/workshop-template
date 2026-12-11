#!/bin/bash

set -euo pipefail

for dir in ../../exercises/*; do

	mkdir -p ../../references/"$(basename $dir)"

	for test in ../../inputs/"$(basename $dir)"/*; do
		if [[ -f "$test" ]]; then
			make -C "$dir/solution/" -s run < "$test" > ../../references/"$(basename $dir)"/input.txt
		fi
	done
done

