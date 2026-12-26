ENTRY(Reset_Handler)

/* REQ-6：フラッシュメモリ 4 KB、RAM 1 KB。収まらなければリンクが失敗する */
MEMORY
{
  FLASH (rx)  : ORIGIN = 0x00000000, LENGTH = 4K
  RAM   (rwx) : ORIGIN = 0x20000000, LENGTH = 1K
}

/* スタックは RAM の一番上から下に向かって使う */
_estack = ORIGIN(RAM) + LENGTH(RAM);

SECTIONS
{
  .isr_vector : { KEEP(*(.isr_vector)) } > FLASH

  .text : { *(.text*) *(.rodata*) . = ALIGN(4); } > FLASH

  .data : { _sdata = .; *(.data*) . = ALIGN(4); _edata = .; } > RAM AT > FLASH
  _sidata = LOADADDR(.data);

  .bss (NOLOAD) : { _sbss = .; *(.bss*) *(COMMON) . = ALIGN(4); _ebss = .; } > RAM
}
