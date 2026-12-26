//! 番地をまちがえても、コンパイラは何も言わない
#![no_std]
#![no_main]

use cortex_m_rt::entry;
use embedded_rust::{exit, puts};

/// UART0（0x4000_C000）のつもりで、1文字まちがえて UART1 の番地を書いた
const UART0_DATA: *mut u32 = 0x4000_D000 as *mut u32;

#[entry]
fn main() -> ! {
    puts("write to 0x4000D000\n");
    for byte in b"hello\n" {
        unsafe { UART0_DATA.write_volatile(u32::from(*byte)) };
    }
    puts("done\n");
    exit();
}
