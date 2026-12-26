CC      = arm-none-eabi-gcc
CFLAGS  = -std=c11 -mcpu=cortex-m3 -mthumb -O2 -Wall -Wextra \
          -ffreestanding -nostdlib -fno-tree-loop-distribute-patterns
QEMU    = qemu-system-arm -M mps2-an385 -nographic \
          -semihosting-config enable=on,target=native

SRCS    = main.c startup.c
DEPS    = $(SRCS) semihost.h link.ld

all: build/fw.elf

build/fw.elf: $(DEPS)
	@mkdir -p build
	$(CC) $(CFLAGS) -T link.ld $(SRCS) -o $@

build/fw-nocopy.elf: $(DEPS)
	@mkdir -p build
	$(CC) $(CFLAGS) -DSKIP_DATA_COPY -T link.ld $(SRCS) -o $@

run: build/fw.elf
	$(QEMU) -kernel $<

run-nocopy: build/fw-nocopy.elf
	$(QEMU) -kernel $<

size: build/fw.elf
	arm-none-eabi-size $<

vectors: build/fw.elf
	arm-none-eabi-objdump -s -j .isr_vector $<

symbols: build/fw.elf
	arm-none-eabi-nm -n $<

clean:
	$(RM) build/*.elf

.PHONY: all run run-nocopy size vectors symbols clean
