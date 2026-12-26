//! 第3章の main.c に当たる：起動して1行出して終了する
#![no_std]
#![no_main]

use cortex_m_rt::entry;
use embedded_rust::{exit, putc, puts};

static mut BOARD_ID: u8 = 7;

#[entry]
fn main() -> ! {
    // volatile で読むのは、コンパイラが 7 を埋め込んで BOARD_ID を消さないようにするため
    let id = unsafe { (&raw const BOARD_ID).read_volatile() };
    puts("boot board=");
    putc(b'0' + id);
    putc(b'\n');
    exit();
}
