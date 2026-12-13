EXEC=app

CC=gcc
CFLAGS+= -std=c2x -Wall -Wextra -g
CFLAGS+= -D_XOPEN_SOURCE
LDLIBS:= -lm

ODIR:=obj
SRC := naval_radar.c
OBJS = $(patsubst %,$(ODIR)/%,$(SRC:.c=.o))

all: clean $(EXEC)

-include $(ODIR)/*.d

$(EXEC): $(OBJS)
	$(CC) -o $@ $^ $(LDFLAGS) $(LDLIBS)

$(ODIR)/%.o: %.c | $(ODIR)
	$(CC) $(CFLAGS) -c $< -o $@ -MMD -MF $(@:.o=.d)

$(ODIR):
	mkdir -p $@

clean:
	$(RM) $(EXEC)
	$(RM) -rf $(ODIR) build.log

warnings:
	@$(CC) $(CFLAGS) -fsyntax-only $(SRC) 2>&1 | tee build.log
	@if grep -q 'warning:' build.log; then echo "WARNINGS DETECTED"; exit 1; else echo "NO WARNING (1/1)"; fi

TESTS := $(sort $(wildcard tests/$(if $(LEVEL),$(LEVEL)-*,*).yaml))

test: all
	@for file in $(TESTS); do echo "== $$file"; baygon -v -t $$file; done

check: clean $(EXEC)
	@python3 tests/check.py $(TESTS) $(GROUP) $(if $(ALL),--all)

points: clean $(EXEC)
	@python3 tests/points.py $(TESTS) $(GROUP)

.PHONY: check points test warnings clean all
.DEFAULT: app