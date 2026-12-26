MOSQUITTO ?= $(shell brew --prefix mosquitto)/sbin/mosquitto
PYTHON ?= python

# TLS で接続するときの共通のオプション（$(1) は証明書の名前）
TLS = -h 127.0.0.1 -p 8883 --cafile certs/ca.crt --cert certs/$(1).crt --key certs/$(1).key

# 裏で起動して PID を控える  $(call spawn,名前,コマンド)
define spawn
	@mkdir -p build
	@if [ -f build/$(1).pid ] && kill -0 $$(cat build/$(1).pid) 2>/dev/null; then echo "$(1): already running"; exit 1; fi
	@nohup $(2) > build/$(1).log 2>&1 < /dev/null & echo $$! > build/$(1).pid
	@sleep 0.7
	@kill -0 $$(cat build/$(1).pid) || { cat build/$(1).log; rm -f build/$(1).pid; exit 1; }
	@echo "$(1) started"
endef

# シャドウの実験：ブローカー（1883）とシャドウのサービス
start:
	$(call spawn,broker,$(MOSQUITTO) -c mosquitto.conf)
	$(call spawn,shadow,$(PYTHON) -u shadow_service.py)

certs:
	sh gen_certs.sh

# 証明書の実験：TLS のブローカー（8883）
start-tls:
	@chmod 600 acl.conf
	$(call spawn,broker-tls,$(MOSQUITTO) -c mosquitto-tls.conf)

# 証明書なし、自分のトピック、他人のトピック、知らない CA の順に試す
tls-test:
	@echo '--- 1. 証明書なし'
	@mosquitto_pub -h 127.0.0.1 -p 8883 --cafile certs/ca.crt -t devices/dev-001/telemetry -m hi || true
	@echo '--- 2. dev-001 が自分と dev-002 のトピックに送る'
	@mosquitto_sub $(call TLS,app) -t 'devices/#' -v -W 3 > build/app.log 2>/dev/null & sub=$$!; sleep 1; \
	mosquitto_pub $(call TLS,dev-001) -V mqttv5 -q 1 -t devices/dev-001/telemetry -m 'from dev-001'; \
	mosquitto_pub $(call TLS,dev-001) -V mqttv5 -q 1 -t devices/dev-002/telemetry -m 'fake dev-002'; \
	wait $$sub || true
	@echo '--- アプリに届いたもの'
	@cat build/app.log
	@echo '--- 3. 別の CA が署名した dev-001 の証明書'
	@mosquitto_pub $(call TLS,fake) -t devices/dev-001/telemetry -m hi || true

# dev-001 の証明書を失効させ、ブローカーを再起動して試す
revoke:
	openssl ca -config ca.cnf -keyfile certs/ca.key -cert certs/ca.crt -revoke certs/dev-001.crt
	openssl ca -config ca.cnf -keyfile certs/ca.key -cert certs/ca.crt -gencrl -out certs/crl.pem

revoke-test:
	@echo '--- dev-001'
	@mosquitto_pub $(call TLS,dev-001) -t devices/dev-001/telemetry -m hi && echo ok || true
	@echo '--- dev-002'
	@mosquitto_pub $(call TLS,dev-002) -t devices/dev-002/telemetry -m hi && echo ok || true

# このフォルダで起動したものを全部止める
stop:
	@for name in shadow broker broker-tls; do \
	  if [ -f build/$$name.pid ]; then kill $$(cat build/$$name.pid) 2>/dev/null || true; rm -f build/$$name.pid; echo "$$name stopped"; fi; \
	done

.PHONY: start certs start-tls tls-test revoke revoke-test stop
