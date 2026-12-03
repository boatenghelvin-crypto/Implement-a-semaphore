#include "kernel/types.h"
#include "user/user.h"
int main(void) {
  int p[2], status, pid;
  char c;
  if(sem_init(0) < 0 || pipe(p) < 0) exit(1);
  for(int i=0; i<2; i++) {
    pid = fork();
    if(pid < 0) exit(1);
    if(pid == 0) {
      close(p[0]);
      printf("Child %d: waiting\n", i+1);
      write(p[1], "r", 1);
      close(p[1]);
      if(sem_wait() < 0) exit(1);
      printf("Child %d: acquired permit\n", i+1);
      exit(0);
    }
  }
  close(p[1]);
  for(int i=0; i<2; i++) if(read(p[0], &c, 1)!=1) exit(1);
  close(p[0]);
  printf("Parent: signal first permit\n");
  if(sem_signal()<0 || wait(&status)<0 || status!=0) exit(1);
  printf("Parent: signal second permit\n");
  if(sem_signal()<0 || wait(&status)<0 || status!=0) exit(1);
  printf("PASS: both children completed\n");
  exit(0);
}
