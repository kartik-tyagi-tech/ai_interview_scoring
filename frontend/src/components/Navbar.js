import React from "react";
import { Link } from "react-router-dom";

function Navbar() {
  return (
    <nav className="sticky top-0 z-20 border-b border-white/5 bg-[#030712]/80 backdrop-blur-md">
      <div className="mx-auto flex w-full max-w-6xl items-center justify-between px-6 py-4">
        <Link to="/" className="text-xl font-bold tracking-tight text-white flex items-center space-x-2">
           <svg className="w-5 h-5 text-indigo-500" fill="none" viewBox="0 0 24 24" stroke="currentColor">
              <path strokeLinecap="round" strokeLinejoin="round" strokeWidth={2} d="M13 10V3L4 14h7v7l9-11h-7z" />
           </svg>
           <span>Interview<span className="font-light text-slate-400">IQ</span></span>
        </Link>
        <Link
          to="/setup"
          className="rounded border border-indigo-500/30 bg-indigo-500/10 px-4 py-1.5 text-sm font-medium text-indigo-400 transition hover:bg-indigo-500/20 hover:text-indigo-300"
        >
          Initialize Practice
        </Link>
      </div>
    </nav>
  );
}

export default Navbar;
