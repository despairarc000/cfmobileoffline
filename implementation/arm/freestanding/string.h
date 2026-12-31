#ifndef ARM_FIXTURE_STRING_H
#define ARM_FIXTURE_STRING_H
#include <stddef.h>
void *memcpy(void *restrict dst,const void *restrict src,size_t count);
void *memmove(void *dst,const void *src,size_t count);
void *memset(void *dst,int value,size_t count);
#endif
