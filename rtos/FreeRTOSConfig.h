#ifndef FREERTOS_CONFIG_H
#define FREERTOS_CONFIG_H

#define configUSE_PREEMPTION             1    /* 優先度の高いタスクが割り込んで走る */
#define configUSE_TIME_SLICING           1    /* 同じ優先度は順番に走る */
#define configTICK_RATE_HZ               1000 /* 1ティック = 1ミリ秒（のつもり） */
#define configMAX_PRIORITIES             5
#define configMINIMAL_STACK_SIZE         4096 /* アイドルタスクのスタック（ワード数） */
#define configMAX_TASK_NAME_LEN          12
#define configTICK_TYPE_WIDTH_IN_BITS    TICK_TYPE_WIDTH_32_BITS
#define configUSE_MUTEXES                1
#define configUSE_IDLE_HOOK              0
#define configUSE_TICK_HOOK              0
#define configSUPPORT_DYNAMIC_ALLOCATION 1

#define INCLUDE_vTaskDelay               1
#define INCLUDE_xTaskDelayUntil          1
#define INCLUDE_vTaskDelete              1
#define INCLUDE_uxTaskPriorityGet        1

#endif
