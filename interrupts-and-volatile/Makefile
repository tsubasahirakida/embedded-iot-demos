CC      = arm-none-eabi-gcc
CFLAGS  = -std=c11 -mcpu=cortex-m3 -mthumb -Wall -Wextra \
          -ffreestanding -nostdlib -fno-tree-loop-distribute-patterns
OPT     = -O2
QEMU    = qemu-system-arm -M mps2-an385 -nographic \
          -semihosting-config enable=on,target=native
ONE     = -accel tcg,one-insn-per-tb=on

COMMON  = startup.c
DEPS    = $(COMMON) semihost.h uart.h systick.h link.ld
BUILD   = @mkdir -p build && $(CC) $(CFLAGS) -T link.ld

all: build/ticks.elf build/ticks-novolatile.elf build/ticks-novolatile-O0.elf \
     build/counter.elf build/counter-protect.elf

build/ticks.elf: ticks.c $(DEPS)
	$(BUILD) $(OPT) ticks.c $(COMMON) -o $@

build/ticks-novolatile.elf: ticks.c $(DEPS)
	$(BUILD) $(OPT) -DFLAG_QUAL= ticks.c $(COMMON) -o $@

build/ticks-novolatile-O0.elf: ticks.c $(DEPS)
	$(BUILD) -O0 -DFLAG_QUAL= ticks.c $(COMMON) -o $@

build/counter.elf: counter.c $(DEPS)
	$(BUILD) $(OPT) counter.c $(COMMON) -o $@

build/counter-protect.elf: counter.c $(DEPS)
	$(BUILD) $(OPT) -DPROTECT counter.c $(COMMON) -o $@

run: build/ticks.elf
	$(QEMU) -kernel $<

# volatile を外した版。終わらないので 3 秒後に止める
run-novolatile: build/ticks-novolatile.elf
	$(QEMU) -kernel $< < /dev/null & pid=$$!; \
	sleep 3; kill $$pid; wait $$pid || true

run-novolatile-O0: build/ticks-novolatile-O0.elf
	$(QEMU) -kernel $<

dis: build/ticks.elf
	arm-none-eabi-objdump -d --no-show-raw-insn --disassemble=main $<

dis-novolatile: build/ticks-novolatile.elf
	arm-none-eabi-objdump -d --no-show-raw-insn --disassemble=main $<

dis-counter: build/counter.elf
	arm-none-eabi-objdump -d --no-show-raw-insn --disassemble=main $<

run-counter: build/counter.elf
	$(QEMU) -kernel $<

run-counter-one: build/counter.elf
	$(QEMU) $(ONE) -kernel $<

run-protect: build/counter-protect.elf
	$(QEMU) -kernel $<

run-protect-one: build/counter-protect.elf
	$(QEMU) $(ONE) -kernel $<

clean:
	$(RM) build/*.elf

.PHONY: all run run-novolatile run-novolatile-O0 dis dis-novolatile dis-counter \
        run-counter run-counter-one run-protect run-protect-one clean
