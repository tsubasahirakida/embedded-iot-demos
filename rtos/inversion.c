/*
 * 優先度逆転。引数なしはバイナリセマフォ、引数に mutex を付けると mutex で
 * 共有資源を守る。
 */
#include <string.h>
#include "common.h"
#include "semphr.h"

static SemaphoreHandle_t lock; /* 共有資源の鍵 */

static void low_task(void *arg)
{
  (void)arg;
  xSemaphoreTake(lock, portMAX_DELAY); /* 鍵を取る。取れるまで待つ */
  log_event("low   : take lock");
  busy_ms(10); /* 鍵を持ったまま 10ミリ秒の仕事 */
  log_event("low   : give lock");
  xSemaphoreGive(lock); /* 鍵を返す */
  print_logs_and_exit(); /* 最後に走り終わるのは low */
}

static void middle_task(void *arg)
{
  (void)arg;
  vTaskDelay(pdMS_TO_TICKS(5));
  log_event("middle: start");
  busy_ms(100); /* 鍵を使わない 100ミリ秒の仕事 */
  log_event("middle: end");
  vTaskDelete(NULL);
}

static void high_task(void *arg)
{
  (void)arg;
  vTaskDelay(pdMS_TO_TICKS(3));
  log_event("high  : wait for lock");
  unsigned before = now_ms();
  xSemaphoreTake(lock, portMAX_DELAY);
  static char message[48];
  snprintf(message, sizeof message, "high  : got lock (waited %u ms)",
           now_ms() - before);
  log_event(message);
  xSemaphoreGive(lock);
  vTaskDelete(NULL);
}

int main(int argc, char **argv)
{
  start_ns = now_ns(CLOCK_MONOTONIC);

  if (argc > 1 && strcmp(argv[1], "mutex") == 0) {
    puts("lock: mutex");
    lock = xSemaphoreCreateMutex();
  } else {
    puts("lock: binary semaphore");
    lock = xSemaphoreCreateBinary();
    xSemaphoreGive(lock); /* 作った直後は「取れない」状態なので、1回返しておく */
  }

  xTaskCreate(low_task, "low", 4096, NULL, 1, NULL);
  xTaskCreate(middle_task, "middle", 4096, NULL, 2, NULL);
  xTaskCreate(high_task, "high", 4096, NULL, 3, NULL);

  vTaskStartScheduler();
  return 1;
}
