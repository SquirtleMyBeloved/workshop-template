CC := gcc
CFLAGS := -Wall -Wextra -std=c99
SRCS := $(wildcard *.c)
TARGET := program

.PHONY: run clean

$(TARGET): $(SRCS)
	$(CC) $(CFLAGS) -o $@ $^

run: $(TARGET)
	./$(TARGET)

clean:
	rm -f $(TARGET)