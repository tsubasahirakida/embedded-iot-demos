#include <zephyr/kernel.h>

/* 20ミリ秒眠っては、1行出す */
static void sensor_thread(void *p1, void *p2, void *p3)
{
  for (int i = 0; i < 3; i++) {
    k_msleep(20);
    printk("%3u ms  sensor\n", k_uptime_get_32());
  }
}

/* 眠らずに 80ミリ秒ぶん回る */
static void report_thread(void *p1, void *p2, void *p3)
{
  printk("%3u ms  report: start\n", k_uptime_get_32());
  for (int i = 0; i < 80; i++) {
    k_busy_wait(1000); /* 1000 マイクロ秒、CPU を使って待つ */
  }
  printk("%3u ms  report: end\n", k_uptime_get_32());
}

/* 名前、スタックの大きさ（バイト）、関数、引数3つ、優先度、オプション、開始の遅れ */
K_THREAD_DEFINE(sensor_id, 1024, sensor_thread, NULL, NULL, NULL, 5, 0, 0);
K_THREAD_DEFINE(report_id, 1024, report_thread, NULL, NULL, NULL, 7, 0, 0);
