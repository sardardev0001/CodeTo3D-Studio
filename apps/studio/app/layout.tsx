import type { Metadata } from 'next';
import './studio.css';
export const metadata: Metadata = {title:'CodeTo3D Studio',description:'Local code-first 3D workspace'};
export default function Layout({children}:{children:React.ReactNode}) {return <html lang="en"><body>{children}</body></html>}
