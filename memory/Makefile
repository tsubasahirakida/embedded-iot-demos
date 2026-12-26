CC      = arm-none-eabi-gcc
CFLAGS  = -std=c11 -mcpu=cortex-m3 -mthumb -O2 -Wall -Wextra \
          -ffreestanding -nostdlib -fno-tree-loop-distribute-patterns
QEMU    = qemu-system-arm -M mps2-an385 -nographic \
          -semihosting-config enable=on,target=native

COMMON  = startup.c
DEPS    = $(COMMON) semihost.h uart.h print.h systick.h link.ld
BUILD   = @mkdir -p build && $(CC) $(CFLAGS) -T link.ld

PROGS   = sizes sizes-bss sizes-data overflow overflow-nosp wrap endian pool

all: $(PROGS:%=build/%.elf)

build/sizes.elf: sizes.c $(DEPS)
	$(BUILD) sizes.c $(COMMON) -o $@

build/sizes-bss.elf: sizes.c $(DEPS)
	$(BUILD) -DBUF sizes.c $(COMMON) -o $@

build/sizes-data.elf: sizes.c $(DEPS)
	$(BUILD) -DBUF_INIT sizes.c $(COMMON) -o $@

build/overflow.elf: overflow.c $(DEPS)
	$(BUILD) -fstack-usage overflow.c $(COMMON) -o $@

build/overflow-nosp.elf: overflow.c $(DEPS)
	$(BUILD) -DNO_SP_RESET overflow.c $(COMMON) -o $@

build/%.elf: %.c $(DEPS)
	$(BUILD) $< $(COMMON) -o $@

size: build/sizes.elf build/sizes-bss.elf build/sizes-data.elf
	arm-none-eabi-size $^

symbols: build/sizes-bss.elf
	arm-none-eabi-nm --size-sort -S $<

overflow: build/overflow.elf
	$(QEMU) -kernel $<

# QEMU に、何もない番地への読み書きを記録させる。最初の3行だけ表示
overflow-log: build/overflow.elf
	$(QEMU) -d unimp -D build/unimp.log -kernel $<
	head -3 build/unimp.log

# 1回の呼び出しがスタックを何バイト使うか
stack-usage: build/overflow.elf
	cat build/*overflow.su

# HardFault のハンドラでスタックを戻さない版。QEMU が異常終了する
overflow-nosp: build/overflow-nosp.elf
	-$(QEMU) -kernel $<

wrap: build/wrap.elf
	$(QEMU) -kernel $<

endian: build/endian.elf
	$(QEMU) -kernel $<

pool: build/pool.elf
	$(QEMU) -kernel $<

clean:
	$(RM) build/*.elf build/*.su build/unimp.log

.PHONY: all size symbols overflow overflow-log stack-usage overflow-nosp wrap endian pool clean
