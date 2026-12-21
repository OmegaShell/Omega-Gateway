import {getLlama,LlamaChatSession} from 'node-llama-cpp'
import http from 'node:http'
const llama=await getLlama({gpu:false})
const model=await llama.loadModel({modelPath:'./model.gguf'})
const context=await model.createContext({contextSize:2048,threads:3})
http.createServer(async(req,res)=>{
if (context.sequencesLeft === 0) {res.writeHead(429);res.end();return}
let body='';for await(const x of req)body+=x
const q=JSON.parse(body)
const session=new LlamaChatSession({contextSequence:context.getSequence()})
const prompt=JSON.stringify(q.messages.at(-1).content)
const out=await session.prompt(prompt,{temperature:0,maxTokens:32})
const usage=session.sequence.tokenMeter.getState()
session.dispose({disposeSequence:true})
res.writeHead(200,{'Content-Type':'text/event-stream'})
for(const [delta,finish_reason] of [[{role:'assistant',content:out},null],[{},'stop']])res.write('data: '+JSON.stringify({id:'chatcmpl-test',object:'chat.completion.chunk',created:1,model:q.model,choices:[{index:0,delta,finish_reason}],usage:{prompt_tokens:usage.usedInputTokens,completion_tokens:usage.usedOutputTokens,total_tokens:usage.usedInputTokens+usage.usedOutputTokens}})+'\n\n')
res.end('data: [DONE]\n\n')
}).listen(Number(process.env.LAB_MODEL_PORT || 11434),'127.0.0.1')
