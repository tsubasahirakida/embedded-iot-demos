/* 2つのデモで使う道具：時計、CPU を使う処理、ログ */
#include <stdint.h>
#include <stdio.h>
#include <stdlib.h>
#include <time.h>
#include <unistd.h>
#include "FreeRTOS.h"
#include "task.h"

static uint64_t now_ns(clockid_t clock)
{
  struct timespec ts;
  clock_gettime(clock, &ts);
  return (uint64_t)ts.tv_sec * 1000000000u + (uint64_t)ts.tv_nsec;
}

/* Mac の時計で測った、起動からのミリ秒 */
static uint64_t start_ns;

static unsigned now_ms(void)
{
  return (unsigned)((now_ns(CLOCK_MONOTONIC) - start_ns) / 1000000u);
}

/*
 * 「このタスク自身が」CPU を ms ミリ秒使うまで回り続ける。
 * ほかのタスクに中断されている間は数えない。
 * （POSIX ポートではタスクが Mac のスレッドなので、スレッドの CPU 時間で測れる）
 */
static void busy_ms(unsigned ms)
{
  uint64_t end = now_ns(CLOCK_THREAD_CPUTIME_ID) + (uint64_t)ms * 1000000u;
  while (now_ns(CLOCK_THREAD_CPUTIME_ID) < end) {}
}

/* 実行中は配列にためて、最後にまとめて出す */
static struct {
  unsigned ms;
  const char *text;
  unsigned priority;
} logs[64];
static unsigned log_count;

static void log_event(const char *text)
{
  taskENTER_CRITICAL();
  if (log_count < 64) {
    logs[log_count].ms = now_ms();
    logs[log_count].text = text;
    logs[log_count].priority = (unsigned)uxTaskPriorityGet(NULL);
    log_count++;
  }
  taskEXIT_CRITICAL();
}

static void print_logs_and_exit(void)
{
  vTaskSuspendAll();
  for (unsigned i = 0; i < log_count; i++) {
    printf("%4u ms  prio %u  %s\n", logs[i].ms, logs[i].priority, logs[i].text);
  }
  fflush(stdout);
  _exit(0); /* すべてのスレッドごと、ここで終える */
}
