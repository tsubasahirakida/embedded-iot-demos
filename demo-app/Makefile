CC        = arm-none-eabi-gcc
CFLAGS    = -std=c11 -mcpu=cortex-m3 -mthumb -O2 -Wall -Wextra \
            -ffreestanding -nostdlib -fno-tree-loop-distribute-patterns
MOSQUITTO ?= $(shell brew --prefix mosquitto)/sbin/mosquitto
PYTHON    ?= python

SOURCES = firmware/main.c firmware/startup.c
DEPS    = $(SOURCES) firmware/frame.h firmware/hw.h firmware/sensor.h firmware/link.ld

# make start BAD=1 で、壊れたフレームを混ぜる版を動かす
FIRMWARE = $(if $(BAD),build/fw-bad.elf,build/fw.elf)

QEMU = qemu-system-arm -M mps2-an385 -display none -monitor none \
       -serial tcp:127.0.0.1:4321,server=on,wait=off \
       -trace led_change_intensity

all: build/fw.elf build/fw-bad.elf

build/fw.elf: $(DEPS)
	@mkdir -p build
	$(CC) $(CFLAGS) -T firmware/link.ld $(SOURCES) -o $@

build/fw-bad.elf: $(DEPS)
	@mkdir -p build
	$(CC) $(CFLAGS) -DBAD_FRAMES -T firmware/link.ld $(SOURCES) -o $@

size: build/fw.elf
	arm-none-eabi-size $<

# 関数ごとのスタックの使用量（バイト）
stack-usage:
	@mkdir -p build
	$(CC) $(CFLAGS) -fstack-usage -c firmware/main.c -o build/main.o
	@cat build/main.su

# ダッシュボードの依存を入れる（最初の1回）
setup:
	npm --prefix dashboard install

# 裏で起動して PID を控える  $(call spawn,名前,コマンド)
define spawn
	@mkdir -p build
	@if [ -f build/$(1).pid ] && kill -0 $$(cat build/$(1).pid) 2>/dev/null; then echo "$(1): already running"; exit 1; fi
	@nohup $(2) > build/$(1).log 2>&1 < /dev/null & echo $$! > build/$(1).pid
	@sleep 0.7
	@kill -0 $$(cat build/$(1).pid) || { cat build/$(1).log; rm -f build/$(1).pid; exit 1; }
	@echo "$(1) started"
endef

# $(call halt,名前)
define halt
	@if [ -f build/$(1).pid ]; then \
	  pid=$$(cat build/$(1).pid); kill -CONT $$pid 2>/dev/null; kill $$pid 2>/dev/null; \
	  for i in $$(seq 50); do kill -0 $$pid 2>/dev/null || break; sleep 0.1; done; \
	  rm -f build/$(1).pid; echo "$(1) stopped"; \
	fi
endef

start: start-broker start-qemu start-gateway start-dashboard
	@echo "open http://127.0.0.1:5173"

start-broker:
	$(call spawn,broker,$(MOSQUITTO) -c mosquitto.conf)

start-qemu: $(FIRMWARE)
	$(call spawn,qemu,$(QEMU) -kernel $(FIRMWARE))

start-gateway:
	$(call spawn,gateway,$(PYTHON) -u gateway/gateway.py)

start-dashboard:
	$(call spawn,dashboard,node dashboard/node_modules/vite/bin/vite.js dashboard)

stop: stop-dashboard stop-gateway stop-qemu stop-broker

stop-broker:
	$(call halt,broker)

stop-qemu:
	$(call halt,qemu)

stop-gateway:
	$(call halt,gateway)

stop-dashboard:
	$(call halt,dashboard)

status:
	@for name in broker qemu gateway dashboard; do \
	  if [ -f build/$$name.pid ] && kill -0 $$(cat build/$$name.pid) 2>/dev/null; then echo "$$name: running"; else echo "$$name: stopped"; fi; \
	done

logs:
	@tail -n 20 build/gateway.log

.PHONY: all size stack-usage setup start start-broker start-qemu start-gateway start-dashboard \
        stop stop-broker stop-qemu stop-gateway stop-dashboard status logs
