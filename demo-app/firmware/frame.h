/* 機器とゲートウェイの間のフレーム。gateway/frames.py と同じ約束 */
#include <stdint.h>

/* 機器 → ゲートウェイ（8バイト）
 * 0xA5, 種類, 連番, 温度（下位）, 温度（上位）, 状態, 予備, チェックサム */
#define FRAME_START     0xA5u
#define FRAME_TELEMETRY 0x01u
#define TELEMETRY_SIZE  8u

/* ゲートウェイ → 機器（5バイト）
 * 0x5A, 命令, 値（下位）, 値（上位）, チェックサム */
#define COMMAND_START     0x5Au
#define COMMAND_THRESHOLD 0x01u
#define COMMAND_SIZE      5u

/* 先頭から n バイトの XOR */
static inline uint8_t xor_sum(const uint8_t *p, uint32_t n)
{
  uint8_t sum = 0;
  for (uint32_t i = 0; i < n; i++) {
    sum ^= p[i];
  }
  return sum;
}

/* 温度は 0.1℃ 単位の整数（245 = 24.5℃）。下の桁のバイトが先 */
static inline void encode_telemetry(uint8_t *out, uint8_t seq, int16_t temp, uint8_t led)
{
  out[0] = FRAME_START;
  out[1] = FRAME_TELEMETRY;
  out[2] = seq;
  out[3] = (uint8_t)temp;
  out[4] = (uint8_t)((uint16_t)temp >> 8);
  out[5] = led ? 1u : 0u; /* ビット0 = LED 点灯中 */
  out[6] = 0;
  out[7] = xor_sum(out, TELEMETRY_SIZE - 1);
}

typedef struct {
  uint8_t buf[COMMAND_SIZE];
  uint32_t len;
} command_parser;

/* 1バイトずつ渡す。命令がそろったら 1 を返し、value にしきい値を入れる */
static inline int command_feed(command_parser *p, uint8_t byte, int16_t *value)
{
  p->buf[p->len++] = byte;

  while (p->len > 0) {
    if (p->buf[0] == COMMAND_START) {
      if (p->len < COMMAND_SIZE) {
        return 0; /* まだ足りない */
      }
      if (p->buf[1] == COMMAND_THRESHOLD &&
          xor_sum(p->buf, COMMAND_SIZE - 1) == p->buf[COMMAND_SIZE - 1]) {
        *value = (int16_t)(p->buf[2] | (p->buf[3] << 8));
        p->len = 0;
        return 1;
      }
    }
    /* 目印がないか、壊れている。先頭の1バイトだけ捨てて、続きから探し直す */
    p->len--;
    for (uint32_t i = 0; i < p->len; i++) {
      p->buf[i] = p->buf[i + 1];
    }
  }
  return 0;
}
