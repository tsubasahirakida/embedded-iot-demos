# パスに空白があると失敗するうえ、余分なフォルダが作られるので、最初に止める
ifneq ($(words $(CURDIR)),1)
$(error パスに空白があります。空白のない場所に clone し直してください)
endif

ZEPHYR_TAG = v4.5.1
PYTHON     = python3
WORKSPACE  = $(CURDIR)/workspace
VENV       = $(CURDIR)/.venv
BOARD      = qemu_cortex_m3
BUILD      = $(CURDIR)/build

WEST = $(VENV)/bin/python -m west

# Zephyr SDK の代わりに、Homebrew の arm-none-eabi-gcc を使う
export ZEPHYR_TOOLCHAIN_VARIANT = cross-compile
export CROSS_COMPILE = $(shell which arm-none-eabi-gcc | sed 's/gcc$$//')

# 初回だけ。venv、west、Zephyr 本体、CMSIS のモジュールを取得する
setup:
	$(PYTHON) -m venv $(VENV)
	$(VENV)/bin/pip install west
	$(WEST) init -m https://github.com/zephyrproject-rtos/zephyr \
	  --mr $(ZEPHYR_TAG) -o=--depth=1 $(WORKSPACE)
	cd $(WORKSPACE) && $(WEST) update --narrow -o=--depth=1 cmsis_6
	cd $(WORKSPACE) && $(WEST) packages pip --install

hello:
	cd $(WORKSPACE) && $(WEST) build -p always -b $(BOARD) -d $(BUILD)/hello \
	  zephyr/samples/hello_world

# 同じサンプルを、第3〜6章のボードに向けてビルドする
hello-mps2:
	cd $(WORKSPACE) && $(WEST) build -p always -b mps2/an385 -d $(BUILD)/mps2 \
	  zephyr/samples/hello_world

# Kconfig の設定を1つ変えてビルドする
hello-single:
	cd $(WORKSPACE) && $(WEST) build -p always -b $(BOARD) -d $(BUILD)/single \
	  zephyr/samples/hello_world -- -DCONFIG_MULTITHREADING=n

hello-assert:
	cd $(WORKSPACE) && $(WEST) build -p always -b $(BOARD) -d $(BUILD)/assert \
	  zephyr/samples/hello_world -- -DCONFIG_ASSERT=y

threads:
	cd $(WORKSPACE) && $(WEST) build -p always -b $(BOARD) -d $(BUILD)/threads \
	  $(CURDIR)/threads

# QEMU は自分では終わらないので、3秒後に止める
define run_qemu
	cd $(WORKSPACE) && $(WEST) build -t run -d $(BUILD)/$(1) & \
	sleep 3; kill $$(cat $(BUILD)/$(1)/qemu.pid); wait
endef

run-hello: hello
	$(call run_qemu,hello)

run-hello-mps2: hello-mps2
	$(call run_qemu,mps2)

run-hello-single: hello-single
	$(call run_qemu,single)

run-threads: threads
	$(call run_qemu,threads)

# ビルドで作られた最終のデバイスツリーから、UART の番地を探す
uart-address: hello hello-mps2
	grep -E "zephyr,console|uart0: uart@" \
	  $(BUILD)/hello/zephyr/zephyr.dts $(BUILD)/mps2/zephyr/zephyr.dts

.PHONY: setup hello hello-mps2 hello-single hello-assert threads \
        run-hello run-hello-mps2 run-hello-single run-threads uart-address
