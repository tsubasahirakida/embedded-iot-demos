/* 実物のセンサーの代わり。ゆっくり上下する温度の列（0.1℃ 単位） */
#include <stdint.h>

static const int16_t temperatures[] = {
  260, 262, 265, 268, 272, 276, 279, 282, 286, 290, 293, 296, 298, 300,
  299, 297, 294, 290, 286, 282, 278, 274, 270, 267, 264, 262, 261, 260,
};

#define TEMPERATURE_COUNT (sizeof(temperatures) / sizeof(temperatures[0]))

static inline int16_t sensor_read(uint32_t sample)
{
  return temperatures[sample % TEMPERATURE_COUNT];
}
