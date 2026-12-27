"use client";
import {useEffect,useState} from "react";
import {Shell} from "@/components/shell";
import {UploadCloud,FileText,Trash2,RefreshCw,Search,CheckCircle2} from "lucide-react";
const API=process.env.NEXT_PUBLIC_API_URL||"http://localhost:8000";
type Doc={id:string;filename:string;file_type:string;status:string;chunk_count:number;created_at:string;content_preview:string};
export default function Library(){
 const [docs,setDocs]=useState<Doc[]>([]),[loading,setLoading]=useState(true),[busy,setBusy]=useState(false),[error,setError]=useState(""),[search,setSearch]=useState("");
 async function load(){setLoading(true);try{const r=await fetch(`${API}/api/documents`);if(!r.ok)throw Error("Could not load documents");setDocs(await r.json())}catch(e){setError(e instanceof Error?e.message:"API unavailable")}finally{setLoading(false)}}
 useEffect(()=>{load()},[]);
 async function upload(file?:File){if(!file)return;setBusy(true);setError("");const fd=new FormData();fd.append("file",file);try{const r=await fetch(`${API}/api/documents/upload`,{method:"POST",body:fd}),d=await r.json();if(!r.ok)throw Error(d.detail||"Upload failed");await load()}catch(e){setError(e instanceof Error?e.message:"Upload failed")}finally{setBusy(false)}}
 async function remove(id:string){if(!confirm("Delete this document and its indexed chunks?"))return;try{const r=await fetch(`${API}/api/documents/${id}`,{method:"DELETE"});if(!r.ok)throw Error("Delete failed");setDocs(d=>d.filter(x=>x.id!==id))}catch(e){setError(e instanceof Error?e.message:"Delete failed")}}
 const filtered=docs.filter(d=>d.filename.toLowerCase().includes(search.toLowerCase()));
 return <Shell><section className="page-wrap"><div className="page-heading"><div><label>KNOWLEDGE MANAGEMENT</label><h1>Knowledge library<span>.</span></h1><p>Manage the engineering documents Kagaz can search.</p></div><button className="outline" onClick={load}><RefreshCw size={15}/> Refresh</button></div>
 <label className="upload-zone"><input type="file" accept=".pdf,.docx,.txt,.md" disabled={busy} onChange={e=>{upload(e.target.files?.[0]);e.currentTarget.value=""}}/><UploadCloud size={26}/><b>{busy?"Indexing document...":"Drop a document here or browse files"}</b><small>PDF, DOCX, TXT or Markdown · up to 20 MB</small></label>
 {error&&<div className="error">{error}</div>}<div className="library-toolbar"><div><h2>Your documents <small>{docs.length}</small></h2><p>Indexed content is available for hybrid retrieval.</p></div><div className="search"><Search size={15}/><input value={search} onChange={e=>setSearch(e.target.value)} placeholder="Search documents"/></div></div>
 <div className="document-list">{loading?<p className="empty">Loading...</p>:filtered.length===0?<p className="empty">No documents yet. Upload engineering documentation to begin.</p>:filtered.map(d=><div className="document-row" key={d.id}><div className="file-icon"><FileText/></div><div className="doc-info"><b>{d.filename}</b><small>{d.file_type.toUpperCase()} · {d.chunk_count} chunks · {new Date(d.created_at).toLocaleDateString()}</small><p>{d.content_preview}</p></div><span className="indexed"><CheckCircle2 size={14}/> Indexed</span><button className="delete" onClick={()=>remove(d.id)} title="Delete"><Trash2 size={16}/></button></div>)}</div></section></Shell>
}