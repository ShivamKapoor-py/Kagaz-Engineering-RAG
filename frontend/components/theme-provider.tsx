"use client";
import {createContext,useContext,useEffect,useState} from "react";
type Theme="dark"|"light";
const C=createContext<{theme:Theme;toggle:()=>void}>({theme:"dark",toggle:()=>{}});
export function ThemeProvider({children}:{children:React.ReactNode}){
 const [theme,setTheme]=useState<Theme>("dark");
 useEffect(()=>{const v=localStorage.getItem("kagaz-theme");if(v==="light"||v==="dark")setTheme(v)},[]);
 useEffect(()=>{document.documentElement.dataset.theme=theme;localStorage.setItem("kagaz-theme",theme)},[theme]);
 return <C.Provider value={{theme,toggle:()=>setTheme(t=>t==="dark"?"light":"dark")}}>{children}</C.Provider>;
}
export const useTheme=()=>useContext(C);