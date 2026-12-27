"use client";
import Link from "next/link";
import {usePathname} from "next/navigation";
import {BookOpen,MessageSquare,Activity,Sun,Moon,Sparkles} from "lucide-react";
import {useTheme} from "./theme-provider";
const nav=[{href:"/",label:"Ask Kagaz",icon:MessageSquare},{href:"/library",label:"Knowledge library",icon:BookOpen},{href:"/evaluation",label:"Evaluation",icon:Activity}];
export function Shell({children}:{children:React.ReactNode}){
 const path=usePathname(),{theme,toggle}=useTheme();
 return <div className="app-shell"><aside className="sidebar"><Link href="/" className="brand"><span className="brand-mark"><Sparkles size={19}/></span><span>Kagaz<small>ENGINEERING INTELLIGENCE</small></span></Link><div className="workspace-label">WORKSPACE</div><nav>{nav.map(n=>{const I=n.icon;return <Link key={n.href} href={n.href} className={`nav-link ${path===n.href?"active":""}`}><I size={18}/>{n.label}</Link>})}</nav><div className="sidebar-bottom"><div className="status-card"><i/>System ready<small>Hybrid retrieval enabled</small></div><button className="theme-button" onClick={toggle}>{theme==="dark"?<Sun size={16}/>:<Moon size={16}/>} Switch to {theme==="dark"?"light":"dark"} mode</button><div className="user-chip"><b>K</b><span>Kagaz workspace<small>Engineering knowledge</small></span></div></div></aside><main className="main-area"><header className="topbar"><b className="mobile-brand">✦ Kagaz</b><span>Workspace　/　{nav.find(n=>n.href===path)?.label||"Workspace"}</span><small>● API workspace</small></header>{children}</main></div>
}