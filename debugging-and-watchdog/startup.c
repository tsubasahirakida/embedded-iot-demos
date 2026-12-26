#include <stdint.h>

/* link.ld が決める番地 */
extern uint32_t _estack, _sidata, _sdata, _edata, _sbss, _ebss;

int main(void);

void Reset_Handler(void)
{
  /* 初期値がある変数の値を、フラッシュメモリから RAM へコピーする */
  uint32_t *src = &_sidata;
  for (uint32_t *dst = &_sdata; dst < &_edata; dst++) {
    *dst = *src++;
  }

  /* 初期値がない変数の場所を 0 で埋める（.noinit は埋めない） */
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

/* 使わないプログラムでは Default_Handler になる */
void NMI_Handler(void) __attribute__((weak, alias("Default_Handler")));
void SysTick_Handler(void) __attribute__((weak, alias("Default_Handler")));

/* ベクタテーブル：電源が入ると CPU が読む番地の表 */
__attribute__((section(".isr_vector"), used))
static void (*const vectors[16])(void) = {
  (void (*)(void))&_estack, /*  0: スタックの初期値 */
  Reset_Handler,            /*  1: リセット */
  NMI_Handler,              /*  2: NMI（このボードではウォッチドッグ） */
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
};
