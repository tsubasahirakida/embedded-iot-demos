#!/bin/sh
# 実験用の認証局（CA）と証明書を certs/ に作る。秘密鍵を含むので、コミットしない。
set -eu
cd "$(dirname "$0")"
mkdir -p certs
umask 077

# 楕円曲線の鍵。曲線は名前で記録する（macOS 標準の LibreSSL は、指定しないと
# 曲線の値をそのまま書き込み、OpenSSL の側で拒まれる）
EC="-newkey ec -pkeyopt ec_paramgen_curve:prime256v1 -pkeyopt ec_param_enc:named_curve"

# 秘密鍵と自己署名の CA 証明書を作る  make_ca ファイル名 CN
make_ca() {
  openssl req -config ca.cnf -x509 $EC -nodes \
    -keyout "certs/$1.key" -out "certs/$1.crt" -days 30 -subj "/CN=$2" 2>/dev/null
}

# CA の署名入りの証明書を作る  issue ファイル名 CN CA名 拡張
issue() {
  openssl req $EC -nodes \
    -keyout "certs/$1.key" -out "certs/$1.csr" -subj "/CN=$2" 2>/dev/null
  printf '%s\nauthorityKeyIdentifier=keyid\n' "$4" > "certs/$1.ext"
  openssl x509 -req -sha256 -in "certs/$1.csr" -CA "certs/$3.crt" -CAkey "certs/$3.key" \
    -CAcreateserial -out "certs/$1.crt" -days 30 -extfile "certs/$1.ext" 2>/dev/null
  rm -f "certs/$1.csr" "certs/$1.ext"
}

make_ca ca demo-ca
make_ca rogue-ca other-ca

issue server  localhost ca "subjectAltName=DNS:localhost,IP:127.0.0.1
extendedKeyUsage=serverAuth"
issue dev-001 dev-001   ca       "extendedKeyUsage=clientAuth"
issue dev-002 dev-002   ca       "extendedKeyUsage=clientAuth"
issue app     app       ca       "extendedKeyUsage=clientAuth"
issue fake    dev-001   rogue-ca "extendedKeyUsage=clientAuth"

# 空の失効リスト（どれも無効にしていない状態）
: > certs/index.txt
openssl ca -config ca.cnf -gencrl -keyfile certs/ca.key -cert certs/ca.crt \
  -out certs/crl.pem 2>/dev/null

echo "created: certs/ (ca, server, dev-001, dev-002, app, fake)"
