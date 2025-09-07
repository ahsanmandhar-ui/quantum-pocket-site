import {useState} from "react";
export default function Advanced(){const [circuit,setCircuit]=useState("hadamard");const [numQ,setNumQ]=useState(2);const [shots,setShots]=useState(512);const [result,setResult]=useState(null);const [loading,setLoading]=useState(false);
async function runDemo(){setLoading(true);const res=await fetch(`${process.env.NEXT_PUBLIC_API_BASE||"http://localhost:8000"}/api/quantum/run`,
{method:"POST",headers:{"Content-Type":"application/json"},body:JSON.stringify({circuit_type:circuit,num_qubits:Number(numQ),shots:Number(shots)})});
const data=await res.json();setResult(data);setLoading(false);}
return(<div style={{padding:24,fontFamily:"Inter,Arial"}}><h1>Quantum Demo</h1>
  <select value={circuit} onChange={e=>setCircuit(e.target.value)}><option value="hadamard">Hadamard</option><option value="ghz">GHZ</option><option value="bell">Bell</option><option value="random">Random</option></select>
  <input type="number" min="1" max="5" value={numQ} onChange={e=>setNumQ(e.target.value)}/>
  <input type="number" min="128" max="2048" value={shots} onChange={e=>setShots(e.target.value)}/>
  <button onClick={runDemo} disabled={loading}>{loading?"Running...":"Run Quantum Demo"}</button>
  {result&&<pre>{JSON.stringify(result,null,2)}</pre>}</div>)}
