MOSQUITTO ?= $(shell brew --prefix mosquitto)/sbin/mosquitto
PID = build/mosquitto.pid
LOG = build/mosquitto.log

# ブローカーを裏で起動する（止めるときは make stop）
start:
	@mkdir -p build
	@if [ -f $(PID) ] && kill -0 $$(cat $(PID)) 2>/dev/null; then echo "already running"; exit 1; fi
	@nohup $(MOSQUITTO) -c mosquitto.conf > $(LOG) 2>&1 < /dev/null & echo $$! > $(PID)
	@sleep 0.5
	@kill -0 $$(cat $(PID)) || { cat $(LOG); rm -f $(PID); exit 1; }
	@echo "mosquitto started on 127.0.0.1:1883"

stop:
	@if [ -f $(PID) ]; then kill $$(cat $(PID)) 2>/dev/null || true; rm -f $(PID); echo "mosquitto stopped"; else echo "not running"; fi

log:
	@cat $(LOG)

# 2台ぶんの測定値を、ワイルドカードでまとめて受ける
pubsub:
	@mosquitto_sub -v -t 'devices/+/telemetry' -C 2 -W 5 & sub=$$!; sleep 0.5; \
	mosquitto_pub -t devices/dev-001/telemetry -m '{"seq": 1, "temp_c": 24.5, "led": false}'; \
	mosquitto_pub -t devices/dev-002/telemetry -m '{"seq": 7, "temp_c": 31.0, "led": true}'; \
	wait $$sub

# 先に送っておき、あとから subscribe する
retain:
	@mosquitto_pub -t devices/dev-001/status -m online -r
	@mosquitto_pub -t devices/dev-001/telemetry -m '{"seq": 2, "temp_c": 24.6, "led": false}'
	@mosquitto_sub -v -t 'devices/dev-001/#' -W 2 2>/dev/null || true
	@mosquitto_pub -t devices/dev-001/status -r -n

# 受ける側が止まっている間に、QoS 0 と QoS 1 で1通ずつ送る
qos:
	@mosquitto_sub -i logger -c -q 1 -t devices/dev-001/telemetry -E
	@mosquitto_pub -t devices/dev-001/telemetry -q 0 -m 'sent with qos 0'
	@mosquitto_pub -t devices/dev-001/telemetry -q 1 -m 'sent with qos 1'
	@mosquitto_sub -i logger -c -q 1 -t devices/dev-001/telemetry -v -W 2 2>/dev/null || true
	@mosquitto_sub -i logger -t unused -E

# すべてのトピックを眺める（Ctrl-C で終了）
watch:
	@mosquitto_sub -v -t '#'

.PHONY: start stop log pubsub retain qos watch
