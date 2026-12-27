import type {Metadata} from "next";
import "./globals.css";
import {ThemeProvider} from "@/components/theme-provider";
export const metadata:Metadata={title:"Kagaz — Engineering Knowledge Intelligence",description:"Ask engineering documents with grounded, cited AI answers."};
export default function RootLayout({children}:{children:React.ReactNode}){return <html lang="en" suppressHydrationWarning><body><ThemeProvider>{children}</ThemeProvider></body></html>}