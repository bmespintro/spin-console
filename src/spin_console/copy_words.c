#include <stddef.h>
#include <stdint.h>

void copy_words(volatile uint32_t *dst, const volatile uint32_t *src, size_t n)
{
    for (size_t i = 0; i < n; i++)
        dst[i] = src[i];
}
