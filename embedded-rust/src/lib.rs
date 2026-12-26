//! 各プログラムで共通の部品：UART への出力と、パニックしたときの止まり方
#![no_std]

use core::fmt::Write;
use core::panic::PanicInfo;
use cortex_m_semihosting::debug;

/// lm3s6965evb の UART0 のデータレジスタ
const UART0_DATA: *mut u32 = 0x4000_C000 as *mut u32;

/// `write!` の出力先
pub struct Uart;

impl Write for Uart {
    fn write_str(&mut self, s: &str) -> core::fmt::Result {
        puts(s);
        Ok(())
    }
}

/// QEMU 向けの最小の送信。実機ではクロックと UART の有効化が先に要る
pub fn puts(s: &str) {
    for byte in s.bytes() {
        putc(byte);
    }
}

pub fn putc(byte: u8) {
    // 番地が正しいことは、書いた人が保証する
    unsafe { UART0_DATA.write_volatile(u32::from(byte)) };
}

/// QEMU を終了する（セミホスティング）
pub fn exit() -> ! {
    debug::exit(debug::EXIT_SUCCESS);
    loop {}
}

/// パニックしたら、場所と理由を出して止まる
#[panic_handler]
fn panic(info: &PanicInfo) -> ! {
    let _ = writeln!(Uart, "{info}");
    debug::exit(debug::EXIT_FAILURE);
    loop {}
}
