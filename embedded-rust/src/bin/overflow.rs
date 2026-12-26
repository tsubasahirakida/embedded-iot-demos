//! u8 の 255 に 1 を足す
#![no_std]
#![no_main]

use core::fmt::Write;
use core::hint::black_box;
use cortex_m_rt::entry;
use embedded_rust::{Uart, exit};

#[entry]
fn main() -> ! {
    let count: u8 = black_box(255);
    let _ = writeln!(Uart, "wrapping_add: {}", count.wrapping_add(1));
    let _ = writeln!(Uart, "count + 1   : {}", count + 1);
    exit();
}
