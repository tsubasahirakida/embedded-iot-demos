/* 優先度の高いタスクが、低いタスクの長い計算を中断して先に走る */
#include "common.h"

/* 20ミリ秒ごとに起きて、2ミリ秒だけ働く */
static void sensor_task(void *arg)
{
  (void)arg;
  TickType_t wake = xTaskGetTickCount();
  for (int i = 0; i < 3; i++) {
    vTaskDelayUntil(&wake, pdMS_TO_TICKS(20)); /* 次の時刻まで眠る */
    log_event("sensor: start");
    busy_ms(2);
    log_event("sensor: end");
  }
  vTaskDelete(NULL); /* このタスクを終える */
}

/* 眠らずに 100ミリ秒ぶん計算する */
static void report_task(void *arg)
{
  (void)arg;
  log_event("report: start");
  busy_ms(100);
  log_event("report: end");
  print_logs_and_exit();
}

int main(void)
{
  start_ns = now_ns(CLOCK_MONOTONIC);

  /* 引数は、関数、名前、スタックの大きさ（ワード数）、引数、優先度、ハンドル */
  xTaskCreate(sensor_task, "sensor", 4096, NULL, 2, NULL);
  xTaskCreate(report_task, "report", 4096, NULL, 1, NULL);

  vTaskStartScheduler(); /* ここから先は戻ってこない */
  return 1;
}
