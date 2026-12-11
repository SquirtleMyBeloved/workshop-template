CC := gcc
CFLAGS := -Wall -Wextra -std=c99
SRCS := $(wildcard *.c)
C_TARGET := program

RUSTC := rustc
RUSTFLAGS := -D warnings
RS_SRCS := $(wildcard *.rs)
RUST_TARGET := rust_program

PYTHON := python3
PY_SRCS := $(wildcard *.py)
SCRIPT := $(firstword $(PY_SRCS))

ifneq ($(strip $(wildcard *.c)),)
  DETECTED_LANG := c
else ifneq ($(strip $(wildcard *.rs)),)
  DETECTED_LANG := rust
else ifneq ($(strip $(wildcard *.py)),)
  DETECTED_LANG := python
else
  DETECTED_LANG := unknown
endif

ifeq ($(DETECTED_LANG),c)
.PHONY: build run clean

build: $(C_TARGET)

$(C_TARGET): $(SRCS)
	$(CC) $(CFLAGS) -o $@ $^

run: $(C_TARGET)
	./$(C_TARGET)

clean:
	rm -f $(C_TARGET)
endif

ifeq ($(DETECTED_LANG),rust)
.PHONY: build run clean

build: $(RUST_TARGET)

$(RUST_TARGET): $(RS_SRCS)
	$(RUSTC) $(RUSTFLAGS) -o $@ $(firstword $(RS_SRCS))

run: $(RUST_TARGET)
	./$(RUST_TARGET)

clean:
	rm -f $(RUST_TARGET)
endif

ifeq ($(DETECTED_LANG),python)
.PHONY: build run clean

build:
	@true

run:
	$(PYTHON) $(SCRIPT)

clean:
	rm -rf __pycache__ src/__pycache__ *.pyc src/*.pyc
endif

ifeq ($(DETECTED_LANG),unknown)
.PHONY: build run clean

build run clean:
	$(error No .c, .rs, or .py files found in $(CURDIR))
endif
CC := gcc
CFLAGS := -Wall -Wextra -std=c99
SRCS := $(wildcard *.c)
C_TARGET := program

RUSTC := rustc
RUSTFLAGS := -D warnings
RS_SRCS := $(wildcard *.rs)
RUST_TARGET := rust_program

PYTHON := python3
PY_SRCS := $(wildcard *.py)
SCRIPT := $(firstword $(PY_SRCS))

ifneq ($(strip $(wildcard *.c)),)
  DETECTED_LANG := c
else ifneq ($(strip $(wildcard *.rs)),)
  DETECTED_LANG := rust
else ifneq ($(strip $(wildcard *.py)),)
  DETECTED_LANG := python
else
  DETECTED_LANG := unknown
endif

ifeq ($(DETECTED_LANG),c)
.PHONY: build run clean

build: $(C_TARGET)

$(C_TARGET): $(SRCS)
	$(CC) $(CFLAGS) -o $@ $^

run: $(C_TARGET)
	./$(C_TARGET)

clean:
	rm -f $(C_TARGET)
endif

ifeq ($(DETECTED_LANG),rust)
.PHONY: build run clean

build: $(RUST_TARGET)

$(RUST_TARGET): $(RS_SRCS)
	$(RUSTC) $(RUSTFLAGS) -o $@ $(firstword $(RS_SRCS))

run: $(RUST_TARGET)
	./$(RUST_TARGET)

clean:
	rm -f $(RUST_TARGET)
endif

ifeq ($(DETECTED_LANG),python)
.PHONY: build run clean

build:
	@true

run:
	$(PYTHON) $(SCRIPT)

clean:
	rm -rf __pycache__ src/__pycache__ *.pyc src/*.pyc
endif

ifeq ($(DETECTED_LANG),unknown)
.PHONY: build run clean

build run clean:
	$(error No .c, .rs, or .py files found in $(CURDIR))
endif

