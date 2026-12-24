// Runtime English reader. meSpeak by N. Landsteiner (GPL), CommonJS port:
// https://github.com/mikolalysenko/mespeak . No text is sent to the CDN.
const base = "https://cdn.jsdelivr.net/npm/mespeak@2.0.2/";
async function get(file, hash) {
  const response = await fetch(base+file, { integrity: "sha256-"+hash, credentials:"omit",referrerPolicy:"no-referrer" });
  if (!response.ok) throw Error(file);
  return response.text();
}
async function init() {
  const [core,wrapper,config,voice] = await Promise.all([
    get("src/ESpeak.js","jFs6bql42vkYH5WaPKzT4NCcSPtzyrUcEEQWvraK/Gs="),
    get("src/index.js","wmHD1dgzxsk/LmBifdIDDX7/uQDUzUo71odhrxMmjPU="),
    get("src/mespeak_config.json","MEGjopmOxuqQPUY/Y7bE2pQOUsoUiZe0aDUHTR75mDU="),
    get("voices/en/en-us.json","xix4R0iDpnXxIwvyzLwlRu8pDa2rg6Zhh6aNildFVws=")
  ]);
  const lib = {}, api = {};
  new Function("module",core)(lib);
  new Function("module","require",wrapper)(api,()=>lib.exports);
  const engine=api.exports;
  engine.loadConfig(JSON.parse(config));
  engine.loadVoice(JSON.parse(voice));
  return engine;
}
let ready;
self.onmessage=async ({data:{id,text,rate}})=>{
  try {
    if (!ready) ready=init();
    const engine=await ready;
    // One media item for a passage. Keep exact sentence offsets for seeking.
    const parts=[], offsets=[];
    let size=0, header;
    for (const sentence of Array.isArray(text) ? text : [text]) {
      const wav=new Uint8Array(engine.speak(sentence,{rawdata:"array",speed:Math.round(153*rate),amplitude:100}));
      const h=new DataView(wav.buffer);
      if (wav.length<46 || h.getUint32(0)!==0x52494646 || h.getUint32(36)!==0x64617461 ||
          h.getUint16(22,true)!==1 || h.getUint16(34,true)!==16) throw Error("Unexpected PCM");
      header=wav.subarray(0,44);
      const hz=h.getUint32(24,true);
      const pcm=new Int16Array(wav.buffer,44);
      // Only shorten long quiet tails. Leave speech and normal internal pauses intact.
      let last=pcm.length;
      while (last>0 && Math.abs(pcm[last-1])<12) last--;
      const n=Math.min(pcm.length,last+Math.round(hz*.22));
      offsets.push(size/(2*hz));
      parts.push(wav.subarray(44,44+2*n)); size+=2*n;
    }
    const bytes=new Uint8Array(44+size);
    bytes.set(header); let cursor=44;
    for (const part of parts) { bytes.set(part,cursor); cursor+=part.length; }
    const v=new DataView(bytes.buffer);
    v.setUint32(4,bytes.length-8,true); v.setUint32(40,size,true);
    self.postMessage({id,bytes,offsets},[bytes.buffer]);
  } catch(e) { ready=null; self.postMessage({id,error:String(e)}); }
};
