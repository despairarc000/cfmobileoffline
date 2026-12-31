/* Freestanding fixture support: ISO C byte operations only, not engine or OS calls. */
#include <stddef.h>
#include <stdint.h>
#include "string.h"
void *memcpy(void *restrict dst,const void *restrict src,size_t n){
    volatile unsigned char *d=dst;const volatile unsigned char *s=src;
    for(size_t i=0;i<n;i++)d[i]=s[i];
    return dst;
}
void *memmove(void *dst,const void *src,size_t n){
    volatile unsigned char *d=dst;const volatile unsigned char *s=src;
    if((uintptr_t)d<(uintptr_t)s){for(size_t i=0;i<n;i++)d[i]=s[i];}
    else{while(n){n--;d[n]=s[n];}}
    return dst;
}
void *memset(void *dst,int value,size_t n){
    volatile unsigned char *d=dst;
    for(size_t i=0;i<n;i++)d[i]=(unsigned char)value;
    return dst;
}
/* AAPCS compiler-emitted memory helper variants have standard parameter order. */
void __aeabi_memcpy(void*d,const void*s,size_t n){(void)memcpy(d,s,n);}
void __aeabi_memcpy4(void*d,const void*s,size_t n){(void)memcpy(d,s,n);}
void __aeabi_memcpy8(void*d,const void*s,size_t n){(void)memcpy(d,s,n);}
void __aeabi_memmove(void*d,const void*s,size_t n){(void)memmove(d,s,n);}
void __aeabi_memmove4(void*d,const void*s,size_t n){(void)memmove(d,s,n);}
void __aeabi_memmove8(void*d,const void*s,size_t n){(void)memmove(d,s,n);}
void __aeabi_memset(void*d,size_t n,int c){(void)memset(d,c,n);}
void __aeabi_memset4(void*d,size_t n,int c){(void)memset(d,c,n);}
void __aeabi_memset8(void*d,size_t n,int c){(void)memset(d,c,n);}
void __aeabi_memclr(void*d,size_t n){(void)memset(d,0,n);}
void __aeabi_memclr4(void*d,size_t n){(void)memset(d,0,n);}
void __aeabi_memclr8(void*d,size_t n){(void)memset(d,0,n);}
