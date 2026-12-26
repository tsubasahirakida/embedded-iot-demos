//! unsafe で囲むとコンパイルは通る。ただし第5章の volatile なしと同じ書き方
#![no_std]
#![no_main]

use cortex_m::peripheral::syst::SystClkSource;
use cortex_m_rt::{entry, exception};
use embedded_rust::{exit, puts};

static mut TICKS: u32 = 0;

#[exception]
fn SysTick() {
    unsafe { TICKS += 1 };
}

#[entry]
fn main() -> ! {
    puts("boot\n");

    let Some(mut core) = cortex_m::Peripherals::take() else {
        exit();
    };
    core.SYST.set_clock_source(SystClkSource::Core);
    core.SYST.set_reload(12_000 - 1);
    core.SYST.clear_current();
    core.SYST.enable_counter();
    core.SYST.enable_interrupt();

    while unsafe { TICKS } < 100 {}
    puts("100 ticks passed\n");
    exit();
}
