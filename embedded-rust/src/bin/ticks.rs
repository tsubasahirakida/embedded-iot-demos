//! 第5章の ticks.c に当たる：SysTick の割り込みで数える
#![no_std]
#![no_main]

use core::cell::Cell;
use cortex_m::peripheral::syst::SystClkSource;
use cortex_m_rt::{entry, exception};
use critical_section::Mutex;
use embedded_rust::{exit, puts};

static TICKS: Mutex<Cell<u32>> = Mutex::new(Cell::new(0));

// 関数の名前が SysTick なら、ベクタテーブルの15番目に入る
#[exception]
fn SysTick() {
    critical_section::with(|cs| {
        let ticks = TICKS.borrow(cs);
        ticks.set(ticks.get() + 1);
    });
}

fn ticks() -> u32 {
    critical_section::with(|cs| TICKS.borrow(cs).get())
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

    for i in 1..=3 {
        while ticks() < i * 100 {}
        puts("100 ticks passed\n");
    }
    puts("done\n");
    exit();
}
