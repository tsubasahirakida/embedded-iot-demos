CARGO   ?= $(HOME)/.cargo/bin/cargo
TARGET  = thumbv7m-none-eabi
RELEASE = target/$(TARGET)/release
ONE     = qemu-system-arm -cpu cortex-m3 -machine lm3s6965evb -nographic \
          -semihosting-config enable=on,target=native \
          -accel tcg,one-insn-per-tb=on

all:
	$(CARGO) build --release

run:
	$(CARGO) run --release --bin boot

run-ticks:
	$(CARGO) run --release --bin ticks

# コンパイルエラーになるのが正しい結果
static-mut:
	-$(CARGO) build --release --bin static_mut --features static-mut

# 終わらない可能性があるので 3 秒後に止める
run-static-mut-unsafe:
	$(CARGO) build --release --bin static_mut_unsafe --features static-mut-unsafe
	qemu-system-arm -cpu cortex-m3 -machine lm3s6965evb -nographic \
	  -semihosting-config enable=on,target=native \
	  -kernel $(RELEASE)/static_mut_unsafe < /dev/null & pid=$$!; \
	sleep 3; kill $$pid 2>/dev/null; wait $$pid || true

dis-static-mut-unsafe:
	$(CARGO) build --release --bin static_mut_unsafe --features static-mut-unsafe
	arm-none-eabi-objdump -d --no-show-raw-insn -C $(RELEASE)/static_mut_unsafe

run-counter:
	$(CARGO) run --release --bin counter

run-counter-one:
	$(CARGO) build --release --bin counter
	$(ONE) -kernel $(RELEASE)/counter

run-bounds:
	-$(CARGO) run --release --bin bounds

run-overflow-debug:
	-$(CARGO) run --bin overflow

run-overflow-release:
	$(CARGO) run --release --bin overflow

run-wrong-address:
	$(CARGO) run --release --bin wrong_address

size:
	$(CARGO) build --release
	arm-none-eabi-size $(RELEASE)/boot $(RELEASE)/boot_fmt $(RELEASE)/ticks
	arm-none-eabi-size -A $(RELEASE)/boot

clean:
	$(CARGO) clean

.PHONY: all run run-ticks static-mut run-static-mut-unsafe run-counter \
        run-counter-one run-bounds run-overflow-debug run-overflow-release \
        run-wrong-address size clean
