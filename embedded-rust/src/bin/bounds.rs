//! 配列の範囲外に、実行時に決まる添字で書く
#![no_std]
#![no_main]

use core::fmt::Write;
use core::hint::black_box;
use cortex_m_rt::entry;
use embedded_rust::{Uart, exit};

#[entry]
fn main() -> ! {
    let mut samples = [0u8; 4];
    let canary = 0xAAu8;

    // black_box は、コンパイラに値を見通させないための関数
    let index: usize = black_box(4);
    let _ = writeln!(Uart, "write samples[{index}]");
    samples[index] = 0x11;

    // ここには来ない
    let _ = writeln!(Uart, "canary={canary:#x} {samples:?}");
    exit();
}
