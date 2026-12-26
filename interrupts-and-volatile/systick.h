#include <stdint.h>

/* Cortex-M3 に内蔵されたタイマー（SysTick）のレジスタ */
#define SYST_CSR (*(volatile uint32_t *)0xE000E010u) /* 制御と状態 */
#define SYST_RVR (*(volatile uint32_t *)0xE000E014u) /* 数え直す値 */
#define SYST_CVR (*(volatile uint32_t *)0xE000E018u) /* 今の値 */

#define CSR_ENABLE    (1u << 0) /* 数え始める */
#define CSR_TICKINT   (1u << 1) /* 0 になったら割り込む */
#define CSR_CLKSOURCE (1u << 2) /* CPU のクロックで数える */

/* cycles クロックごとに割り込みを起こす */
static inline void systick_start(uint32_t cycles)
{
  SYST_RVR = cycles - 1;
  SYST_CVR = 0;
  SYST_CSR = CSR_ENABLE | CSR_TICKINT | CSR_CLKSOURCE;
}

static inline void systick_stop(void)
{
  SYST_CSR = 0;
}
