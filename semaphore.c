#include "types.h"
#include "riscv.h"
#include "spinlock.h"
#include "defs.h"
#include "semaphore.h"

static struct semaphore sem;
void sem_boot(void) {
  initlock(&sem.lock, "semaphore");
}
int sem_init(int n) {
  if(n < 0) return -1;
  acquire(&sem.lock);
  if(sem.initialized) { release(&sem.lock); return -1; }
  sem.count = n;
  sem.initialized = 1;
  release(&sem.lock);
  return 0;
}
int sem_wait(void) {
  acquire(&sem.lock);
  if(!sem.initialized) { release(&sem.lock); return -1; }
  while(sem.count == 0) {
    if(killed(myproc())) { release(&sem.lock); return -1; }
    sleep(&sem, &sem.lock);
  }
  sem.count--;
  release(&sem.lock);
  return 0;
}
int sem_signal(void) {
  acquire(&sem.lock);
  if(!sem.initialized || sem.count == 2147483647) {
    release(&sem.lock); return -1;
  }
  sem.count++;
  wakeup(&sem);
  release(&sem.lock);
  return 0;
}
