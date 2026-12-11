#!/bin/bash

for dir in ../../exercises/*; do
	if [[ -d "$dir/src" ]]; then
		cp -R "$dir"/src/ "$dir"/solution/
	fi
done

