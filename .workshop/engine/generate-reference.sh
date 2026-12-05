#!/bin/bash

for dir in ../../exercises/*; do

	mkdir -p ../../references/"$dir"

	for test in ../../inputs/"$dir"/*; do
		if [[ -f "$test" ]]; then
			make -C "$dir/solution" -s run < "$test" > ../../referece/"$dir"/"$test"
		fi
	done
done