CC      = arm-none-eabi-gcc
CFLAGS  = -std=c11 -mcpu=cortex-m3 -mthumb -O2 -Wall -Wextra \
          -ffreestanding -nostdlib -fno-tree-loop-distribute-patterns
QEMU    = qemu-system-arm -M mps2-an385 -nographic \
          -semihosting-config enable=on,target=native

COMMON  = startup.c
DEPS    = $(COMMON) semihost.h uart.h link.ld
BUILD   = $(CC) $(CFLAGS) -T link.ld

all: build/send.elf build/bits.elf build/echo.elf build/led.elf

build/%.elf: %.c $(DEPS)
	@mkdir -p build
	$(BUILD) $< $(COMMON) -o $@

build/send-notxen.elf: send.c $(DEPS)
	@mkdir -p build
	$(BUILD) -DSKIP_TX_ENABLE send.c $(COMMON) -o $@

run: build/send.elf
	$(QEMU) -kernel $<

# 送信を有効にし忘れた版。終わらないので 3 秒後に止める
run-notxen: build/send-notxen.elf
	$(QEMU) -d guest_errors -kernel $< < /dev/null & pid=$$!; \
	sleep 3; kill $$pid; wait $$pid || true

run-bits: build/bits.elf
	$(QEMU) -kernel $<

run-echo: build/echo.elf
	$(QEMU) -kernel $<

run-led: build/led.elf
	$(QEMU) -trace led_change_intensity -kernel $< < /dev/null 2>&1 | grep USERLED

clean:
	$(RM) build/*.elf

.PHONY: all run run-notxen run-bits run-echo run-led clean
