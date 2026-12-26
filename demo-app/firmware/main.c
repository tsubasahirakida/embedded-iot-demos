/* 温度モニタ：1秒ごとに測って送り、しきい値を超えたら LED を点ける */
#include <stdint.h>

#include "frame.h"
#include "hw.h"
#include "sensor.h"

#define RX_SIZE 16u /* 受信をためる固定長の輪（2のべき乗） */

static volatile uint32_t ticks;    /* 10ミリ秒ごとに増える */
static volatile uint8_t rx_buf[RX_SIZE];
static volatile uint32_t rx_head;  /* 書くのは割り込みハンドラだけ */
static volatile uint32_t rx_tail;  /* 書くのは main だけ */

void SysTick_Handler(void)
{
  ticks++;
}

/* 1バイト届くたびに呼ばれる。ためるだけで、すぐ戻る */
void UART0RX_Handler(void)
{
  UART0_INTCLEAR = INT_RX;
  uint8_t byte = (uint8_t)UART0_DATA;
  if (rx_head - rx_tail < RX_SIZE) { /* 満杯なら捨てる */
    rx_buf[rx_head % RX_SIZE] = byte;
    rx_head++;
  }
}

static void uart_write(const uint8_t *p, uint32_t n)
{
  for (uint32_t i = 0; i < n; i++) {
    while (UART0_STATE & STATE_TXFULL) {}
    UART0_DATA = p[i];
  }
}

static void send_telemetry(uint8_t seq, int16_t temp, uint8_t led)
{
  uint8_t frame[TELEMETRY_SIZE];
  encode_telemetry(frame, seq, temp, led);

#ifdef BAD_FRAMES /* make start BAD=1：わざと壊れたものを混ぜる */
  if (seq % 5 == 3) {
    frame[3] ^= 0x10; /* チェックサムを計算したあとで1ビット化けた */
  }
  if (seq % 7 == 5) {
    static const uint8_t noise[] = {0x00, FRAME_START, 0x13}; /* 雑音 */
    uart_write(noise, sizeof(noise));
  }
#endif

  uart_write(frame, TELEMETRY_SIZE);
}

/* REQ-2：判定は機器の中だけで行う */
static uint8_t update_led(int16_t temp, int16_t threshold)
{
  uint8_t on = temp > threshold;
  FPGAIO_LED0 = on;
  return on;
}

int main(void)
{
  UART0_BAUDDIV = 217; /* 25 MHz / 217 = 約 115200 bps。QEMU は速度を再現しない */
  UART0_CTRL = CTRL_TXEN | CTRL_RXEN | CTRL_RXINTEN;
  NVIC_ISER0 = 1u << 0;

  SYST_RVR = 250000u - 1; /* 25 MHz で 10 ミリ秒 */
  SYST_CVR = 0;
  SYST_CSR = 7u;         /* 有効、割り込みあり、CPU のクロック */

  int16_t threshold = 280; /* REQ-3：初期値 28.0℃ */
  int16_t temp = 0;
  uint32_t sample = 0;
  uint32_t last = 0;
  uint8_t led = update_led(temp, threshold);
  command_parser parser = {.len = 0};

  for (;;) {
    /* 下り：届いたバイトを順に読む */
    while (rx_tail != rx_head) {
      uint8_t byte = rx_buf[rx_tail % RX_SIZE];
      rx_tail++;

      int16_t value;
      if (command_feed(&parser, byte, &value)) {
        threshold = value;
        if (sample > 0) {
          led = update_led(temp, threshold);
        }
      }
    }

    /* 上り：100 回（1 秒）ごとに測って送る（引き算で比べるので回り込んでもよい） */
    if (ticks - last >= 100u) {
      last += 100u;
      temp = sensor_read(sample);
      led = update_led(temp, threshold);
      send_telemetry((uint8_t)sample, temp, led);
      sample++;
    }

    __asm__ volatile("wfi"); /* 次の割り込みまで CPU を止める */
  }
}
