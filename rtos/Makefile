KERNEL     = FreeRTOS-Kernel
KERNEL_TAG = V11.3.3
PORT       = $(KERNEL)/portable/ThirdParty/GCC/Posix

CC     = cc
CFLAGS = -O2 -Wall -Wextra -pthread \
         -I. -I$(KERNEL)/include -I$(PORT) -I$(PORT)/utils

SRCS = $(KERNEL)/tasks.c $(KERNEL)/queue.c $(KERNEL)/list.c \
       $(KERNEL)/portable/MemMang/heap_3.c \
       $(PORT)/port.c $(PORT)/utils/wait_for_event.c

all: build/preempt build/inversion

# カーネルはリポジトリに入れず、タグを固定して取得する
$(KERNEL)/tasks.c:
	git clone --depth 1 --branch $(KERNEL_TAG) \
	  https://github.com/FreeRTOS/FreeRTOS-Kernel $(KERNEL)

$(filter-out $(KERNEL)/tasks.c,$(SRCS)): | $(KERNEL)/tasks.c

build/%: %.c common.h FreeRTOSConfig.h $(SRCS)
	@mkdir -p build
	$(CC) $(CFLAGS) $< $(SRCS) -o $@

run-preempt: build/preempt
	./$<

run-semaphore: build/inversion
	./$<

run-mutex: build/inversion
	./$< mutex

clean:
	$(RM) build/preempt build/inversion

.PHONY: all run-preempt run-semaphore run-mutex clean
