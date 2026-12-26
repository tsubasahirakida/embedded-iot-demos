/* mps2-an385 のレジスタ（第3〜5章で使ったものと、受信の割り込み） */
#include <stdint.h>

#define REG32(addr) (*(volatile uint32_t *)(addr))

/* UART0（CMSDK APB UART） */
#define UART0_DATA     REG32(0x40004000u)
#define UART0_STATE    REG32(0x40004004u)
#define UART0_CTRL     REG32(0x40004008u)
#define UART0_INTCLEAR REG32(0x4000400Cu) /* 1 を書いた割り込みの印が消える */
#define UART0_BAUDDIV  REG32(0x40004010u)

#define STATE_TXFULL (1u << 0)
#define CTRL_TXEN    (1u << 0)
#define CTRL_RXEN    (1u << 1)
#define CTRL_RXINTEN (1u << 3)
#define INT_RX       (1u << 1)

/* Cortex-M3 の割り込みコントローラ（NVIC）。ビット0 = IRQ0 = UART0 の受信 */
#define NVIC_ISER0 REG32(0xE000E100u)

/* SysTick */
#define SYST_CSR REG32(0xE000E010u)
#define SYST_RVR REG32(0xE000E014u)
#define SYST_CVR REG32(0xE000E018u)

/* ボードの LED。ビット0が1個目 */
#define FPGAIO_LED0 REG32(0x40028000u)
