#include <stdint.h>

/* link.ld が決める番地 */
extern uint32_t _estack, _sidata, _sdata, _edata, _sbss, _ebss;

int main(void);
void SysTick_Handler(void); /* main.c で定義する */
void UART0RX_Handler(void); /* main.c で定義する */

void Reset_Handler(void)
{
  /* 初期値がある変数の値を、フラッシュメモリから RAM へコピーする */
  uint32_t *src = &_sidata;
  for (uint32_t *dst = &_sdata; dst < &_edata; dst++) {
    *dst = *src++;
  }

  /* 初期値がない変数の場所を 0 で埋める */
  for (uint32_t *dst = &_sbss; dst < &_ebss; dst++) {
    *dst = 0;
  }

  main();
  for (;;) {}
}

static void Default_Handler(void)
{
  for (;;) {}
}

/* ベクタテーブル：16番目より後ろが、周辺機器の割り込み（IRQ0 から） */
__attribute__((section(".isr_vector"), used))
static void (*const vectors[17])(void) = {
  (void (*)(void))&_estack, /*  0: スタックの初期値 */
  Reset_Handler,            /*  1: リセット */
  Default_Handler,          /*  2: NMI */
  Default_Handler,          /*  3: HardFault */
  Default_Handler,          /*  4: MemManage */
  Default_Handler,          /*  5: BusFault */
  Default_Handler,          /*  6: UsageFault */
  0, 0, 0, 0,               /*  7-10: 予約 */
  Default_Handler,          /* 11: SVCall */
  Default_Handler,          /* 12: DebugMonitor */
  0,                        /* 13: 予約 */
  Default_Handler,          /* 14: PendSV */
  SysTick_Handler,          /* 15: SysTick */
  UART0RX_Handler,          /* 16: IRQ0 = UART0 の受信 */
};
