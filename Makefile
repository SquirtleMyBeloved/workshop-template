PYTHON ?= python3
CLI := .workshop/engine/cli.py
CONFIG ?= workshop.yaml
IMAGE_NAME ?= workshop-env

.PHONY: help scaffold update validate build shell inputs src reference check

help:
	@echo "Available targets:"
	@echo "  make scaffold   Generate Dockerfile, exercise folders, and README index"
	@echo "  make update     Sync Dockerfile, exercises, and README with $(CONFIG)"
	@echo "  make validate   Validate $(CONFIG) without generating files"
	@echo "  make build      Build the workshop Docker image ($(IMAGE_NAME))"
	@echo "  make shell      Start an interactive container in /workspace"
	@echo "  make inputs     Generate exercise input files"
	@echo "  make src        Generate starter files"
	@echo "  make reference  Generate reference outputs"
	@echo "  make check      Run Exercise checker"

scaffold:
	$(PYTHON) $(CLI) scaffold --config $(CONFIG)

update:
	$(PYTHON) $(CLI) update --config $(CONFIG)

validate:
	$(PYTHON) .workshop/engine/config.py

build: Dockerfile
	docker build -t $(IMAGE_NAME) .

shell:
	docker run -it --rm -v "$(CURDIR):/workspace" $(IMAGE_NAME)

inputs:
	cd .workshop/engine && bash ./generate-inputs.sh

reference:
	cd .workshop/engine && bash ./generate-reference.sh

check:
	cd .workshop/engine && bash ./checker.sh

src:
	cd .workshop/engine && $(PYTHON) ./generate-src.py
