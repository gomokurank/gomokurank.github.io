#include <windows.h>
#undef min
#undef max
typedef unsigned int ULONG;typedef unsigned short USHORT;typedef unsigned char UCHAR;
#define __max(a,b) ((a)>(b)?(a):(b))
#define __min(a,b) ((a)<(b)?(a):(b))
#define UInt32x32To64(a,b) ((unsigned long long)(uint32_t)(a)*(uint32_t)(b))
typedef void* HWND; inline HWND FindWindowA(const char*,const char*){return 0;}
