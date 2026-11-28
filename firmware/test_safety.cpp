#include "safety.hpp"
#include <cassert>
#include <iostream>
int main(){
 RearmPolicy p;
 assert(!p.acknowledge(true,true,true,0)); // boot with physical arm closed
 p.observe(false); assert(!p.acknowledge(false,true,true,1));
 assert(!p.acknowledge(true,false,true,2));
 assert(p.acknowledge(true,true,true,3));
 assert(p.consume(true,true,4)); assert(!p.consume(true,true,5));
 p.observe(false);assert(p.acknowledge(true,true,true,10));assert(!p.consume(true,true,5000011));
 p.observe(false);assert(p.acknowledge(true,true,true,20));p.invalidate();assert(!p.consume(true,true,21));
 p.observe(false);assert(p.acknowledge(true,true,true,30));p.observe(false);assert(!p.consume(true,true,31));
 p.observe(false);assert(!p.acknowledge(true,true,false,40));
 p.observe(false);assert(p.acknowledge(true,true,true,50));assert(!p.consume(true,false,51));
 std::cout << "Rearm policy: 10 scenarios passed\n";
}
