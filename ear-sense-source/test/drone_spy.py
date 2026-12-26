"""Page scripts shared by drone.py and moves.py"""
# every sound source that starts and ends, and every line into the loudspeaker that opens and closes
SPY="""window.SRC=new Set();window.LOG=[];window.OUT=new Set();{const P=AudioBufferSourceNode.prototype,st=P.start;P.start=function(t,...a){SRC.add(this);this.addEventListener('ended',()=>SRC.delete(this));LOG.push({t:performance.now(),at:t||0,now:this.context.currentTime,len:this.buffer.duration,loop:this.loop,rate:this.playbackRate.value,buf:this.buffer});return st.call(this,t,...a)};
const c=AudioNode.prototype.connect,d=AudioNode.prototype.disconnect;AudioNode.prototype.connect=function(o,...a){if(o instanceof AudioDestinationNode)OUT.add(this);return c.call(this,o,...a)};AudioNode.prototype.disconnect=function(...a){OUT.delete(this);return d.apply(this,a)}}"""
HIDE="v=>{Object.defineProperty(document,'hidden',{value:v,configurable:true});document.dispatchEvent(new Event('visibilitychange'))}"
