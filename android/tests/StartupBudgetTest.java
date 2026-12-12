package com.maraudersmap.navigation;
public final class StartupBudgetTest {
 static void check(boolean ok){if(!ok)throw new AssertionError();}
 public static void main(String[] args){
 StartupBudget b=new StartupBudget(45000);check(b.remaining(100)==45000);
 b.resume(100);b.resume(200);check(b.remaining(10100)==35000);
 b.pause(10100);b.pause(100000);check(b.remaining(1000000)==35000);
 b.resume(1000000);check(b.remaining(1034999)==1);check(b.remaining(1035000)==0);
 b.pause(1036000);check(b.remaining(1040000)==0);b.reset();check(b.remaining(2000000)==45000);
 b.resume(50);check(b.remaining(40)==45000);b.pause(60);check(b.remaining(80)==44990);
 System.out.println("PASS: foreground-only startup budget, repeated pause/resume and renderer reset");
 }
}
