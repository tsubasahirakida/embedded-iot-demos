#include "semihost.h"
#include "uart.h"

/* mps2-an385 の LED。下位2ビットが LED 2個に対応する */
#define FPGAIO_LED0 REG32(0x40028000u)

int main(void)
{
  FPGAIO_LED0 = 0;           /* 2個とも消灯 */
  FPGAIO_LED0 = 1u << 0;     /* 1個目を点灯 */
  FPGAIO_LED0 |= 1u << 1;    /* 2個目も点灯 */
  FPGAIO_LED0 &= ~(1u << 0); /* 1個目だけ消灯 */
  FPGAIO_LED0 = 0;           /* 2個とも消灯 */

  semihost_exit();
}
