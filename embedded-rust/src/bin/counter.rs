//! unsafe を使わなくても、書き方しだいで更新は消える
#![no_std]
#![no_main]

use core::fmt::Write;
use core::sync::atomic::{AtomicU32, Ordering};
use cortex_m::peripheral::syst::SystClkSource;
use cortex_m_rt::{entry, exception};
use embedded_rust::{Uart, exit};

const LOOPS: u32 = 1_000_000;

static COUNTER: AtomicU32 = AtomicU32::new(0);
static IRQS: AtomicU32 = AtomicU32::new(0);

#[exception]
fn SysTick() {
    IRQS.fetch_add(1, Ordering::Relaxed);
    COUNTER.fetch_add(1, Ordering::Relaxed);
}

/// main と割り込みハンドラで COUNTER を増やし、消えた回数を返す
fn run(syst: &mut cortex_m::peripheral::SYST, add: fn()) -> u32 {
    COUNTER.store(0, Ordering::Relaxed);
    IRQS.store(0, Ordering::Relaxed);
    syst.clear_current();
    syst.enable_counter();

    for _ in 0..LOOPS {
        add();
    }

    syst.disable_counter();
    LOOPS + IRQS.load(Ordering::Relaxed) - COUNTER.load(Ordering::Relaxed)
}

/// 読んで、足して、書く（どれも安全な操作）
fn load_then_store() {
    let value = COUNTER.load(Ordering::Relaxed);
    COUNTER.store(value + 1, Ordering::Relaxed);
}

/// 読んで足して書くまでを、1つの操作にする
fn fetch_add() {
    COUNTER.fetch_add(1, Ordering::Relaxed);
}

#[entry]
fn main() -> ! {
    let Some(mut core) = cortex_m::Peripherals::take() else {
        exit();
    };
    core.SYST.set_clock_source(SystClkSource::Core);
    core.SYST.set_reload(1_000 - 1);
    core.SYST.enable_interrupt();

    let lost = run(&mut core.SYST, load_then_store);
    let _ = writeln!(Uart, "load + store: lost {lost}");
    let lost = run(&mut core.SYST, fetch_add);
    let _ = writeln!(Uart, "fetch_add   : lost {lost}");
    exit();
}
