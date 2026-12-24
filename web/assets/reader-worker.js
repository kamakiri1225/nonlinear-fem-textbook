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
    const bytes=new Uint8Array(engine.speak(text,{rawdata:"array",speed:Math.round(153*rate),amplitude:100}));
    if (bytes.length<46 || bytes[0]!==82) throw Error("No WAV");
    // Seekable PCM, including on mobile players that reject placeholder sizes.
    const v=new DataView(bytes.buffer);
    v.setUint32(4,bytes.length-8,true);
    if (v.getUint32(36)===0x64617461) v.setUint32(40,bytes.length-44,true);
    self.postMessage({id,bytes},[bytes.buffer]);
  } catch(e) { ready=null; self.postMessage({id,error:String(e)}); }
};
