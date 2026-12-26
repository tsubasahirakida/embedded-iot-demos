#include <stdint.h>

/* QEMU に「終了して」と頼む（セミホスティングの SYS_EXIT） */
static inline __attribute__((noreturn)) void semihost_exit(void)
{
  register uint32_t r0 __asm__("r0") = 0x18;    /* SYS_EXIT */
  register uint32_t r1 __asm__("r1") = 0x20026; /* ADP_Stopped_ApplicationExit */
  __asm__ volatile("bkpt 0xAB" : : "r"(r0), "r"(r1) : "memory");
  for (;;) {}
}
