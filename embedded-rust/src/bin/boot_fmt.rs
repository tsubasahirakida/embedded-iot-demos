//! boot.rs を writeln!（書式つきの出力）で書いた版。大きさの比較用
#![no_std]
#![no_main]

use core::fmt::Write;
use cortex_m_rt::entry;
use embedded_rust::{Uart, exit};

static mut BOARD_ID: u8 = 7;

#[entry]
fn main() -> ! {
    let id = unsafe { (&raw const BOARD_ID).read_volatile() };
    let _ = writeln!(Uart, "boot board={id}");
    exit();
}
