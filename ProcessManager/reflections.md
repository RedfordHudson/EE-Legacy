i believe the process manager is finished. proven many capabilities:
- zmq channel monitoring
  - multiple channels
  - multiple fields per channel
  - multiple fields per channel SIMULTANEOUSLY
  - access via clicking on edge
  - data transmission rendered visually via edge color
  - channel address tied to graph data
- process lifecycle management
  - launch/kill via clicking on node
  - processes fully decoupled from instance
  - processes are tied to graph data
  - process state polling + feedback via node color
- general housekeeping; most operations are streamlined

with this, we have the power to easily manage processes and monitor/debug data flow. in theory, this will work with any graph structure. hugely powerful management/debugging tool

additionally, this is built on another zmq layer, which consists of the control units or processes themselves. each control unit is independent and decoupled, but linkable and passes data downstream, towards the generator sinks. they live as python threads, meaning they are highly configurable and interoperable with a maximum variety of interfaces, including live scripting. they plug-in to each other, and indirectly to the generator engines. 

finally, blender works well with TCP. need to migrate to ZMQ. have the code on my PC. but it's working

the infrastructure is ready. graphics engine is ready. begin working on the next level: 
- [NOT IMPLEMENTED] audio engine
- sensor engine
- [NOT IMPLEMENTED] relay node >> sensor bus