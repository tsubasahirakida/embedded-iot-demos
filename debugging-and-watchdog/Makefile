CC      = arm-none-eabi-gcc
CFLAGS  = -std=c11 -mcpu=cortex-m3 -mthumb -Wall -Wextra \
          -ffreestanding -nostdlib -fno-tree-loop-distribute-patterns
QEMU    = qemu-system-arm -M mps2-an385 -nographic \
          -semihosting-config enable=on,target=native
PORT    = 1234

COMMON  = startup.c
DEPS    = $(COMMON) semihost.h uart.h print.h systick.h link.ld
BUILD   = @mkdir -p build && $(CC) $(CFLAGS) -T link.ld

all: build/app.elf build/wdog.elf build/wdog-tick.elf

# デバッガで見る版。-g でソースの行の情報を付け、-O0 で最適化を切る
build/app.elf: app.c $(DEPS)
	$(BUILD) -O0 -g app.c $(COMMON) -o $@

build/wdog.elf: wdog.c $(DEPS)
	$(BUILD) -O2 wdog.c $(COMMON) -o $@

build/wdog-tick.elf: wdog.c $(DEPS)
	$(BUILD) -O2 -DKICK_IN_TICK wdog.c $(COMMON) -o $@

run: build/app.elf
	$(QEMU) -kernel $<

# -S で CPU を止めたまま起動し、デバッガの接続を待つ
debug-server: build/app.elf
	$(QEMU) -gdb tcp:127.0.0.1:$(PORT) -S -kernel $<

# 別のターミナルから接続する
debug: build/app.elf
	lldb $< -o "gdb-remote 127.0.0.1:$(PORT)"

# 決まった操作を流して、終わったら QEMU も止める
debug-script: build/app.elf
	$(QEMU) -gdb tcp:127.0.0.1:$(PORT) -S -kernel $< < /dev/null > build/uart.log 2>&1 & pid=$$!; \
	sleep 1; lldb --batch -s session.lldb $<; \
	kill $$pid 2>/dev/null; wait $$pid || true

wdog: build/wdog.elf
	$(QEMU) -kernel $<

# キックを割り込みに入れた版。リセットされず固まったままなので、6秒後に止める
wdog-tick: build/wdog-tick.elf
	$(QEMU) -kernel $< < /dev/null & pid=$$!; \
	sleep 6; kill $$pid; wait $$pid || true

clean:
	$(RM) build/*.elf build/uart.log

.PHONY: all run debug-server debug debug-script wdog wdog-tick clean
