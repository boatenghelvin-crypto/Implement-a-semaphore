# Run from the supplied project folder: python3 integrate.py /path/to/xv6-riscv
from pathlib import Path
import sys, shutil, re
src=Path(__file__).resolve().parent
root=Path(sys.argv[1]).resolve()
changes={}
def read(p): return (root/p).read_text()
def replace(p,a,b):
    s=changes.get(p,read(p))
    if a not in s: raise RuntimeError('Missing anchor: '+p+' '+a)
    changes[p]=s.replace(a,b,1)
def append(p,s): changes[p]=changes.get(p,read(p))+'\n'+s+'\n'
nums=[int(n) for n in re.findall(r'#define\s+SYS_\w+\s+(\d+)',read('kernel/syscall.h'))]
n=max(nums)+1
for i,name in enumerate(('sem_init','sem_wait','sem_signal')):
    append('kernel/syscall.h',f'#define SYS_{name} {n+i}')
    replace('kernel/syscall.c','static uint64 (*syscalls[])(void) = {',f'extern uint64 sys_{name}(void);\nstatic uint64 (*syscalls[])(void) = {{')
    replace('kernel/syscall.c','static uint64 (*syscalls[])(void) = {',f'static uint64 (*syscalls[])(void) = {{\n[SYS_{name}] sys_{name},')
    append('user/usys.pl',f'entry("{name}");')
append('kernel/defs.h','void sem_boot(void);\nint sem_init(int);\nint sem_wait(void);\nint sem_signal(void);')
append('user/user.h','int sem_init(int);\nint sem_wait(void);\nint sem_signal(void);')
append('kernel/sysproc.c','uint64 sys_sem_init(void) { int n; argint(0, &n); return sem_init(n); }\nuint64 sys_sem_wait(void) { return sem_wait(); }\nuint64 sys_sem_signal(void) { return sem_signal(); }')
replace('kernel/main.c','procinit();','procinit();\n    sem_boot();')
replace('Makefile','OBJS = \\', 'OBJS = \\\n  $K/semaphore.o \\')
replace('Makefile','UPROGS=\\','UPROGS=\\\n  $U/_semtest \\')
for p,s in changes.items(): (root/p).write_text(s)
for p in ('kernel/semaphore.c','kernel/semaphore.h','user/semtest.c'): shutil.copyfile(src/p,root/p)
print('Integration complete. Run make qemu from xv6 root.')
