//! 第5章の C と同じ形で書くと、コンパイルが通らない
#![no_std]
#![no_main]

use cortex_m_rt::{entry, exception};
use embedded_rust::{exit, puts};

static mut TICKS: u32 = 0;

#[exception]
fn SysTick() {
    TICKS += 1;
}

#[entry]
fn main() -> ! {
    // SysTick の開始は省略
    while TICKS < 100 {}
    puts("100 ticks passed\n");
    exit();
}
