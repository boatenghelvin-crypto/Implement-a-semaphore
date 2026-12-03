#ifndef SEMAPHORE_H
#define SEMAPHORE_H
struct semaphore {
  struct spinlock lock;
  int count;
  int initialized;
};
#endif
