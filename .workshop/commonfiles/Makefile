CC := gcc
CFLAGS := -Wall -Wextra -std=c99
C_SRCS := $(wildcard *.c)
C_TARGET := program

CXX := g++
CXXFLAGS := -Wall -Wextra -std=c++17
CXX_SRCS := $(wildcard *.cpp)
CXX_TARGET := program

RUSTC := rustc
RUSTFLAGS := -O
RS_SRCS := $(wildcard *.rs)
RUST_MAIN := main.rs
RUST_TARGET := program

PYTHON := python3
SCRIPT := main.py

ifneq ($(strip $(C_SRCS)),)
  DETECTED_LANG := c
else ifneq ($(strip $(CXX_SRCS)),)
  DETECTED_LANG := cpp
else ifneq ($(strip $(RS_SRCS)),)
  DETECTED_LANG := rust
else ifneq ($(strip $(wildcard *.py)),)
  DETECTED_LANG := python
else
  DETECTED_LANG := unknown
endif

ifeq ($(DETECTED_LANG),c)
.PHONY: build run clean

build: $(C_TARGET)

$(C_TARGET): $(C_SRCS) $(wildcard *.h)
	$(CC) $(CFLAGS) -o $@ $(C_SRCS)

run: $(C_TARGET)
	./$(C_TARGET)

clean:
	rm -f $(C_TARGET)
endif

ifeq ($(DETECTED_LANG),cpp)
.PHONY: build run clean

build: $(CXX_TARGET)

$(CXX_TARGET): $(CXX_SRCS) $(wildcard *.hpp)
	$(CXX) $(CXXFLAGS) -o $@ $(CXX_SRCS)

run: $(CXX_TARGET)
	./$(CXX_TARGET)

clean:
	rm -f $(CXX_TARGET)
endif

ifeq ($(DETECTED_LANG),rust)
.PHONY: build run clean

build: $(RUST_TARGET)

$(RUST_TARGET): $(RUST_MAIN) $(RS_SRCS)
	$(RUSTC) $(RUSTFLAGS) -o $@ $(RUST_MAIN)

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
	rm -rf __pycache__ *.pyc
endif

ifeq ($(DETECTED_LANG),unknown)
.PHONY: build run clean

build run clean:
	$(error No supported source files (.c, .cpp, .rs, or main.py) found in $(CURDIR))
endif